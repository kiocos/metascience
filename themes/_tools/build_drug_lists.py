"""Build themes/<drug>/papers.csv for each drug from PubMed + NIH iCite. Downloads no papers.

Usage: python build_drug_lists.py [drug ...]      (refuses to overwrite a list that already has ticks)

Searched (drug name in the title unless noted):
  review        systematic reviews and meta-analyses: all kept
  class review  systematic reviews of a class / condition that name the drug in the abstract: top N
  trial         randomized trials: top N
  observational cohort, case-control, safety, pregnancy, toxicity, withdrawal: top N
  narrative     most cited non-systematic reviews: top N
Rank = rank by citations + rank by field/year-normalised citations (RCR), so new papers are not swamped by old ones.
Most cited is not the same as best.
"""
import csv, html, json, pathlib, re, shutil, sys, time, urllib.parse, urllib.request
from collections import Counter

THEMES = pathlib.Path(__file__).resolve().parent.parent
OLD = THEMES / "antidepressants-anxiety"
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CAP = {"class review": 120, "trial": 400, "observational": 120, "narrative review": 30}
PRIO = {"review": 45, "class review": 15, "trial": 45, "observational": 20, "narrative review": 0}
SR = ('(meta-analysis[pt] OR "systematic review"[pt] OR "meta-analysis"[ti] OR "systematic review"[ti] OR '
      '"pooled analysis"[ti] OR "Cochrane Database Syst Rev"[ta])')
NOT = ('NOT (animals[mh] NOT humans[mh]) NOT (rats[ti] OR mice[ti] OR rat[ti] OR mouse[ti] OR zebrafish[ti] OR '
       'protocol[ti] OR comment[pt] OR letter[pt] OR editorial[pt] OR "case reports"[pt] OR "published erratum"[pt])')
OBS = ('("cohort studies"[mh] OR "case-control studies"[mh] OR "observational study"[pt] OR cohort[ti] OR pregnancy[ti] OR '
       'safety[ti] OR toxicity[ti] OR overdose[ti] OR poisoning[ti] OR withdrawal[ti] OR dependence[ti] OR abuse[ti] OR '
       'misuse[ti] OR suicid*[ti] OR mortality[ti] OR adverse[ti] OR risk[ti] OR long-term[ti])')
CLASS = ('(antidepressant*[ti] OR SSRI*[ti] OR SNRI*[ti] OR "reuptake inhibitors"[ti] OR benzodiazepine*[ti] OR '
         'antipsychotic*[ti] OR anticonvulsant*[ti] OR antiepileptic*[ti] OR gabapentinoid*[ti] OR "mood stabilizers"[ti] OR '
         'pharmacotherap*[ti] OR pharmacologic*[ti] OR medication*[ti] OR drug*[ti] OR "network meta-analysis"[ti] OR '
         '"opioid antagonists"[ti] OR treatment*[ti] OR interventions[ti])')
LI = ('lithium[ti] AND ("Lithium/therapeutic use"[mh] OR "Lithium Carbonate"[mh] OR "Lithium/adverse effects"[mh] OR '
      '"Lithium Compounds/therapeutic use"[mh] OR "Lithium Compounds/adverse effects"[mh] OR "Antimanic Agents"[mh] OR '
      'bipolar[tiab] OR mania[tiab] OR suicid*[tiab] OR depressi*[tiab] OR "mood"[tiab] OR psychiatr*[tiab]) '
      'NOT (battery[tiab] OR batteries[tiab] OR disilicate[ti] OR ceramic*[ti] OR ion[ti])')
OFF = re.compile(r"\bcats?\b|\bdogs?\b|canine|feline|equine|bioequivalen|bioavailab|dissolution|in vitro|chromatograph|"
                 r"spectrometr|wastewater|nanoparticle|study protocol|rationale and design|design and rationale|"
                 r"cell line|drosophila|batter(y|ies)|disilicate|\bLi-ion|cost-effective|cost effective|budget impact|"
                 r"LC-?/?MS|GC-|\bGLC\b|determination of|quantif|quantitation|voltammetr|fluorimetr|spectrophoto|optical probe|"
                 r"post-?mortem|blood similarities|degradation of|microflora|forensic|\bherbal|acupunct|traditional chinese", re.I)
# Laboratory and formulation papers, dropped unless they are reviews.
LAB = re.compile(r"adsor(ption|bent)|(?<!molar )extraction|assays?\b|immunoassay|\bELISA|\bHPLC|microemulsion|mucoadhesive|dosage form|3D print|"
                 r"detection (of|times)|\bhair\b|microsome|nanorod|monkey|guinea pig|\baminals|animals|stereotyp(y|ed behav)|"
                 r"(bio)?synthesis(,| of| and)|biochar|hydrolysis|bacteria|protein binding|hydrophilic|nitroreduction|amygdala-evoked|"
                 r"binding of warfarin|tubing|experimental characteristics|ciprofloxacin|clonazepam in serum|human plasma\.|elderly woman|: a case report", re.I)
SPECIAL = {"stroke|infarct|\\bMI\\b|heart|cardi|coronary": "", "parkinson|sclerosis|epilep|brain injury": "epilepsy",
           "alzheimer|dementia|cognitive decline": "", "diabet|kidney|dialysis|renal|hepatitis|interferon": "pain",
           "cancer|HIV|COPD|pulmonary|asthma": "", "alcohol|cocaine|opioid|methadone|substance|heroin": "addiction",
           "child|adolesc|pediatric|paediatric|youth|juvenile": "", "pregnan|postpartum|lactati|breast-?feed|prenatal|perinatal|neonat": "",
           "elderly|older|geriatric|late-life|nursing home": ""}
# First match wins. (group, title regex)
GROUPS = [
 ("Pharmacology and interactions", r"pharmacokinetic|pharmacodynamic|\bkinetic|clearance|plasma (level|concentration)|blood levels|serum (level|concentration)|"
                                   r"CYP\d|cytochrome|metaboli[sz]er|genotyp|polymorphism|pharmacogen|interactions? (of|with|between)|coadministration|healthy (volunteer|subject|men|women|human)|normal subjects"),
 ("Pregnancy and lactation", r"pregnan|postpartum|lactati|breast-?(feed|milk)|prenatal|perinatal|neonat|malformation|birth defect|in utero"),
 ("Suicide and self-harm", r"suicid|self-harm"),
 ("Withdrawal, dependence and misuse", r"withdrawal|discontinuation|dependence liab|abuse|misuse|tapering|addiction to"),
 ("Overdose and toxicity", r"overdos|poison|\btoxicity|intoxicat|fatal|mortality"),
 ("Alcohol use", r"alcohol|drinking|drinkers"),
 ("Opioid use", r"opioid (use|depend|addict)|opiate|heroin|opioid-(use|depend)|opioid"),
 ("Other addictions", r"gambl|cocaine|amphetamine|smok|nicotin|cannabis|substance|cravings?|kleptomania|addict"),
 ("Autism, aggression and disruptive behaviour", r"autis|disruptive|conduct|aggressi|ADHD|attention deficit|tourette|tic disorder|irritab|intellectual|retard"),
 ("Dementia", r"dementia|alzheimer|cognitive impairment"),
 ("Bipolar disorder and mania", r"bipolar|mania|manic|mood stabili"),
 ("Schizophrenia and psychosis", r"schizo|psychosis|psychotic|antipsychotic"),
 ("OCD", r"obsessi|\bOCD\b|dysmorphic|trichotillo"),
 ("PTSD", r"traumatic stress|PTSD"),
 ("Panic disorder", r"panic|agoraphob"),
 ("Social anxiety", r"social (anxiety|phobia)"),
 ("Eating disorders and weight", r"bulimi|anorexia nerv|binge|eating disorder|obes|weight"),
 ("Fibromyalgia", r"fibromyalg"),
 ("Epilepsy", r"epilep|seizure|partial-onset"),
 ("Surgery and acute pain", r"postoperative|surg|arthroplasty|preoperat|perioperat|premedicat|anesthe|anaesthe|hysterectomy|cesarean|intubation"),
 ("Neuropathic and chronic pain", r"neuropath|neuralgia|pain|sciatica|radiculopathy|spinal cord|migraine|headache"),
 ("Stroke", r"stroke"),
 ("Menopause and premenstrual", r"menopaus|hot flash|hot flush|vasomotor|premenstrual"),
 ("Sexual function", r"sexual|ejaculat"),
 ("Depression", r"depressi|depressed|dysthymi|antidepress|mood disorder"),
 ("Anxiety", r"anxi"),
 ("Kidney, thyroid and metabolic effects", r"renal|kidney|nephro|thyroid|parathyroid|calcium|prolactin|metabolic|diabet|insipidus"),
 ("Sleep", r"sleep|insomni|restless legs"),
 ("Safety and tolerability", r"safety|adverse|tolerab|side effect|risk|interaction"),
 ("Cognition and performance", r"cogniti|memory|psychomotor|driving|performance|EEG|electroenceph|attention"),
]
_G = {"Pregnancy and lactation", "Suicide and self-harm", "Withdrawal, dependence and misuse", "Overdose and toxicity", "Safety and tolerability"}
_AD = _G | {"Depression", "Anxiety", "Panic disorder", "Social anxiety", "OCD", "PTSD", "Sexual function", "Menopause and premenstrual"}
_BZ = _G | {"Anxiety", "Panic disorder", "Social anxiety", "Depression", "Sleep", "Surgery and acute pain", "Cognition and performance"}
# Class reviews are kept only when their topic is one of the drug's main uses or a safety topic.
MAIN = {"fluoxetine": _AD | {"Eating disorders and weight", "Stroke", "Autism, aggression and disruptive behaviour", "Bipolar disorder and mania"},
        "venlafaxine": _AD | {"Neuropathic and chronic pain", "Bipolar disorder and mania"}, "escitalopram": _AD | {"Stroke"}, "paroxetine": _AD | {"Bipolar disorder and mania"},
        "alprazolam": _BZ, "bromazepam": _BZ, "clonazepam": _BZ | {"Epilepsy", "Bipolar disorder and mania"},
        "pregabalin": _G | {"Neuropathic and chronic pain", "Fibromyalgia", "Epilepsy", "Anxiety", "Social anxiety", "Surgery and acute pain", "Sleep", "Alcohol use", "Opioid use"},
        "risperidone": _G | {"Schizophrenia and psychosis", "Bipolar disorder and mania", "Autism, aggression and disruptive behaviour", "Dementia", "Depression", "PTSD", "OCD", "Kidney, thyroid and metabolic effects", "Eating disorders and weight"},
        "naltrexone": _G | {"Alcohol use", "Opioid use", "Other addictions", "Eating disorders and weight", "Fibromyalgia"},
        "lithium": _G | {"Bipolar disorder and mania", "Depression", "Dementia", "Kidney, thyroid and metabolic effects"}}
EXCLUDE = set("41608027 236112 14606379 10563126 35430736 31467714 7920567 26093687 26051854 9603590".split())   # off-topic, removed by hand after reading the titles
SPARSE = {"bromazepam"}   # few papers name it in the title, so abstracts are searched too
HOME = {"clonazepam": {"epilepsy"}, "pregabalin": {"pain", "epilepsy"}, "naltrexone": {"addiction"}}
OBS_WHY = "Observational or safety study of {}"

# Papers added by hand: (words that must be in the title, year, why). Resolved in PubMed and printed for checking.
LM = {
"fluoxetine": [
 ("Fluoxetine cognitive-behavioral therapy combination adolescents depression TADS", 2004, "TADS: main publicly funded trial in adolescents"),
 ("double-blind randomized placebo-controlled trial fluoxetine children adolescents depression", 1997, "Emslie 1997: basis for paediatric use"),
 ("Restoring TADS RIAT reanalysis", 2025, "Independent reanalysis of TADS"),
 ("Effects of fluoxetine on functional outcomes after acute stroke FOCUS", 2019, "FOCUS: large trial, no benefit on recovery"),
 ("Fluoxetine for motor recovery after acute ischaemic stroke FLAME", 2011, "FLAME: positive result later not confirmed"),
 ("Safety efficacy fluoxetine functional outcome after acute stroke AFFINITY", 2020, "AFFINITY: large stroke trial"),
 ("Safety efficacy fluoxetine functional recovery after acute stroke EFFECTS", 2020, "EFFECTS: large stroke trial"),
 ("Emergence of intense suicidal preoccupation during fluoxetine treatment", 1990, "Started the suicidality debate"),
 ("Fluoxetine and suicide meta-analysis controlled trials", 1991, "Manufacturer's reply on suicidality"),
 ("Initial severity and antidepressant benefits", 2008, "Kirsch 2008: FDA data, small benefit over placebo"),
 ("Fluoxetine treatment premenstrual dysphoria", 1995, "Key trial for premenstrual dysphoria"),
 ("Fluoxetine after weight restoration in anorexia nervosa", 2006, "Key negative trial in anorexia"),
 ("Selective serotonin reuptake inhibitors routine specialist care cognitive behaviour therapy adolescents major depression", 2007, "ADAPT trial"),
 ("Olanzapine/fluoxetine combination bipolar I depression", 2003, "Basis for the combination product")],
"pregabalin": [
 ("Trial of Pregabalin for Acute and Chronic Sciatica", 2017, "PRECISE: no benefit in sciatica"),
 ("Pregabalin treatment of postherpetic neuralgia randomized placebo-controlled", 2003, "Key approval trial"),
 ("Pregabalin fibromyalgia syndrome randomized double-blind placebo-controlled", 2005, "Key fibromyalgia trial"),
 ("Pregabalin for neuropathic pain in adults", 2019, "Current Cochrane review"),
 ("Associations between gabapentinoids and suicidal behaviour unintentional overdoses", 2019, "Large Swedish cohort on harms"),
 ("Pregabalin use early in pregnancy risk of major congenital malformations", 2017, "Large pregnancy cohort"),
 ("Pharmacotherapy for neuropathic pain in adults", 2015, "NeuPSIG review and guideline"),
 ("Perioperative Use of Gabapentinoids Management of Postoperative Acute Pain", 2020, "Challenged routine surgical use"),
 ("Comparison of pregabalin with pramipexole for restless legs", 2014, "Key restless legs trial"),
 ("amitriptyline pregabalin duloxetine diabetic peripheral neuropathic pain OPTION-DM", 2022, "OPTION-DM: head-to-head sequences")],
"venlafaxine": [
 ("Remission rates during treatment with venlafaxine or selective serotonin reuptake inhibitors", 2001, "Origin of the superiority claim; industry pooled data"),
 ("Venlafaxine in management of hot flashes in survivors of breast cancer", 2000, "Key hot flash trial"),
 ("Bupropion-SR sertraline or venlafaxine-XR after failure of SSRIs", 2006, "STAR*D switch step"),
 ("Switching to another SSRI or to venlafaxine adolescents SSRI-resistant depression", 2008, "TORDIA trial"),
 ("Efficacy and tolerability of venlafaxine compared with selective serotonin reuptake inhibitors", 2002, "Smith 2002: disputed superiority"),
 ("Fatal toxicity of serotoninergic and other antidepressant drugs", 2002, "Overdose risk of venlafaxine"),
 ("Low-dose estradiol and the serotonin-norepinephrine reuptake inhibitor venlafaxine vasomotor", 2014, "MsFLASH trial"),
 ("venlafaxine older adults treatment-resistant aripiprazole augmentation", 2015, "Late-life add-on trial")],
"alprazolam": [
 ("Alprazolam in panic disorder and agoraphobia: results from a multicenter trial", 1988, "Cross-National study, basis for approval"),
 ("Alprazolam and exposure alone and combined in panic disorder", 1993, "Marks 1993: disputed the benefit"),
 ("Discontinuation of alprazolam treatment in panic patients", 1987, "Key withdrawal study"),
 ("Alprazolam panic disorder agoraphobia discontinuation effects", 1988, "Cross-National study, withdrawal phase"),
 ("Publication bias alprazolam extended-release panic disorder FDA", 2023, "Unpublished FDA trials shrink the benefit"),
 ("Alprazolam is relatively more toxic than other benzodiazepines in overdose", 2004, "Key overdose study"),
 ("Benzodiazepines versus placebo for panic disorder in adults", 2019, "Cochrane review")],
"escitalopram": [
 ("Trial of Psilocybin versus Escitalopram for Depression", 2021, "Widely debated head-to-head trial"),
 ("Mindfulness-Based Stress Reduction vs Escitalopram Anxiety Disorders", 2023, "Mindfulness versus drug trial"),
 ("Effect of Escitalopram on All-Cause Mortality and Hospitalization heart failure and depression", 2016, "MOOD-HF: no benefit"),
 ("Effect of Escitalopram vs Placebo long-term cardiac outcomes depression acute coronary syndrome", 2018, "EsDEPACS long-term outcome"),
 ("Escitalopram and problem-solving therapy for prevention of poststroke depression", 2008, "Disputed post-stroke prevention trial"),
 ("Escitalopram versus other antidepressive agents for depression", 2009, "Cochrane review"),
 ("Trial of electrical direct-current therapy versus escitalopram for depression", 2017, "ELECT-TDCS"),
 ("Impact of CYP2C19 genotype on escitalopram exposure and therapeutic failure", 2018, "Largest dosing-gene study"),
 ("Escitalopram in the treatment of adolescent depression", 2009, "Basis for adolescent approval"),
 ("Efficacy of escitalopram for hot flashes in healthy menopausal women", 2011, "MsFLASH trial"),
 ("Citalopram, QTc prolongation escitalopram electronic medical record", 2013, "Heart rhythm safety")],
"paroxetine": [
 ("Efficacy of paroxetine in treatment of adolescent major depression randomized controlled trial", 2001, "Study 329: original misreported paper"),
 ("Restoring Study 329", 2015, "Study 329 reanalysis: no benefit, more harm"),
 ("Selective serotonin reuptake inhibitors breast cancer mortality tamoxifen", 2010, "Tamoxifen interaction"),
 ("Effectiveness of paroxetine in the treatment of acute major depression in adults", 2008, "Published plus unpublished trials: small effect"),
 ("Double-blind placebo-controlled comparison imipramine and paroxetine bipolar depression", 2001, "Study 352: ghostwriting allegations"),
 ("Antidepressant drug effects and depression severity patient-level", 2010, "Benefit depends on severity"),
 ("Suicidality paroxetine meta-analysis efficacy psychiatric disorders", 2011, "Manufacturer suicidality analysis"),
 ("paroxetine children adolescents evaluation of suicidal thoughts and behaviors", 2006, "Paediatric suicidality analysis"),
 ("Paroxetine treatment of generalized social phobia", 1998, "Key social anxiety trial"),
 ("Suicide attempts in clinical trials with paroxetine randomised against placebo", 2005, "Independent look at suicide attempts"),
 ("Paroxetine first trimester congenital cardiac malformations", 2008, "Birth defect risk")],
"risperidone": [
 ("Risperidone in children with autism and serious behavioral problems", 2002, "RUPP trial, basis for autism use"),
 ("Effectiveness of antipsychotic drugs in patients with chronic schizophrenia", 2005, "CATIE: main independent comparison"),
 ("Risperidone in the treatment of schizophrenia", 1994, "Marder 1994, North American approval trial"),
 ("comparison of risperidone and haloperidol for the prevention of relapse in patients with schizophrenia", 2002, "Csernansky relapse trial"),
 ("Effectiveness of atypical antipsychotic drugs in patients with Alzheimer's disease", 2006, "CATIE-AD: harms offset benefits"),
 ("Relapse risk after discontinuation of risperidone in Alzheimer's disease", 2012, "ADAD trial"),
 ("Comparative efficacy and tolerability of 15 antipsychotic drugs schizophrenia multiple-treatments", 2013, "Leucht network meta-analysis"),
 ("Comparative efficacy and tolerability of 32 oral antipsychotics", 2019, "Huhn network meta-analysis"),
 ("Risk of death with atypical antipsychotic drug treatment for dementia", 2005, "Basis for the boxed warning"),
 ("Long-acting risperidone and oral antipsychotics in unstable schizophrenia", 2011, "Large negative trial of the injection"),
 ("Adjunctive risperidone treatment for antidepressant-resistant symptoms of chronic military service-related PTSD", 2011, "Large negative PTSD trial"),
 ("Oral Risperidone Haloperidol or Placebo for Symptoms of Delirium palliative care", 2017, "Worse than placebo in delirium"),
 ("Double-blind comparison first- and second-generation antipsychotics early-onset schizophrenia TEOSS", 2008, "TEOSS trial")],
"naltrexone": [
 ("Combined pharmacotherapies and behavioral interventions for alcohol dependence COMBINE", 2006, "COMBINE: largest US trial"),
 ("Naltrexone in the treatment of alcohol dependence", 1992, "Volpicelli 1992: first positive trial"),
 ("Naltrexone and coping skills therapy for alcohol dependence", 1992, "O'Malley 1992: first positive trial"),
 ("Naltrexone in the treatment of alcohol dependence", 2001, "Krystal 2001: negative VA trial"),
 ("Efficacy and tolerability of long-acting injectable naltrexone for alcohol dependence", 2005, "Basis for approval of the injection"),
 ("Injectable extended-release naltrexone for opioid dependence", 2011, "Basis for opioid approval"),
 ("Comparative effectiveness of extended-release naltrexone versus buprenorphine-naloxone opioid relapse prevention", 2018, "X:BOT head-to-head trial"),
 ("Extended-Release Naltrexone to Prevent Opioid Relapse in Criminal Justice Offenders", 2016, "Key trial after prison"),
 ("Opioid antagonists for alcohol dependence", 2010, "Cochrane review"),
 ("Oral naltrexone maintenance treatment for opioid dependence", 2011, "Cochrane review"),
 ("Pharmacotherapy for adults with alcohol use disorders in outpatient settings", 2014, "JAMA review"),
 ("Pharmacotherapy for Alcohol Use Disorder systematic review", 2023, "Updated JAMA review"),
 ("Bupropion and Naltrexone in Methamphetamine Use Disorder", 2021, "ADAPT-2 trial"),
 ("Effect of naltrexone plus bupropion on weight loss overweight obese COR-I", 2010, "Main weight loss trial"),
 ("Effect of Naltrexone-Bupropion on Major Adverse Cardiovascular Events", 2016, "Trial stopped after early data release"),
 ("Low-dose naltrexone for the treatment of fibromyalgia", 2013, "Low-dose use")],
"lithium": [
 ("Lithium salts in the treatment of psychotic excitement", 1949, "Cade 1949: discovery"),
 ("Lithium plus valproate combination therapy versus monotherapy relapse prevention bipolar I BALANCE", 2010, "BALANCE trial"),
 ("Lithium in the prevention of suicide in mood disorders updated systematic review", 2013, "Main review on suicide"),
 ("Lithium Treatment in the Prevention of Repeat Suicide-Related Outcomes in Veterans", 2022, "Large negative suicide trial"),
 ("Lithium toxicity profile systematic review and meta-analysis", 2012, "Main safety review"),
 ("Long-term lithium therapy for bipolar disorder systematic review", 2004, "Main maintenance review"),
 ("Lithium Use in Pregnancy and the Risk of Cardiac Malformations", 2017, "Largest pregnancy cohort"),
 ("Suicide risk in patients treated with lithium", 2005, "Danish registry study"),
 ("Lithium for acute mania", 2019, "Cochrane review"),
 ("Prophylactic lithium therapeutic myth", 1968, "Early challenge to prophylaxis"),
 ("Lithium for prevention of mood episodes in bipolar disorders", 2014, "Severus review"),
 ("Disease-modifying properties of long-term lithium treatment for amnestic mild cognitive impairment", 2011, "Key dementia prevention trial"),
 ("Effects of lithium on suicide and suicidal behaviour systematic review meta-analysis randomised trials", 2022, "Challenge to the anti-suicide effect"),
 ("Lithium deficiency and the onset of Alzheimer's disease", 2025, "New hypothesis on lithium and Alzheimer's"),
 ("Long-term effects of lithium on renal thyroid and parathyroid function", 2015, "Large lab data cohort"),
 ("A placebo-controlled 18-month trial of lamotrigine and lithium maintenance", 2003, "Maintenance trial with lithium arm")],
"clonazepam": [
 ("clonazepam panic disorder dose-response", 1997, "Key dose-finding trial in panic disorder"),
 ("Efficacy safety gradual discontinuation clonazepam panic disorder", 1999, "Large panic disorder trial with a tapering phase"),
 ("Double-blind placebo-controlled comparison clonazepam alprazolam panic disorder", 1991, "Head-to-head with alprazolam and placebo"),
 ("Treatment of social phobia with clonazepam and placebo", 1993, "Key social anxiety trial"),
 ("Tapering clonazepam in patients with panic disorder", 2010, "Withdrawal after at least 3 years of use"),
 ("long-term treatment of panic disorder with clonazepam or paroxetine", 2012, "Long-term comparison with paroxetine"),
 ("Clonazepam REM sleep behavior disorder Parkinson's placebo-controlled", 2019, "Placebo-controlled test of a common use"),
 ("Clonazepam monotherapy for treating people with newly diagnosed epilepsy", 2022, "Cochrane review"),
 ("clonazepam stomatodynia", 2004, "Key burning mouth trial"),
 ("augmentation and switch strategies for refractory social anxiety disorder", 2014, "Add-on to sertraline"),
 ("Benzodiazepines versus placebo for panic disorder in adults", 2019, "Cochrane review")],
"bromazepam": [
 ("Bromazepam generalized anxiety placebo", 1984, "Placebo-controlled anxiety trial")],
}


def get(url, data=None, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=90) as r:
                time.sleep(0.4)
                return json.loads(r.read(), strict=False)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def search(term, n=5000):
    r = get(EU + "esearch.fcgi", urllib.parse.urlencode(
        {"db": "pubmed", "retmode": "json", "retmax": n, "term": term}).encode())["esearchresult"]
    if "count" not in r:
        raise RuntimeError(r)
    return r["idlist"]


IC, SM = {}, {}
def icite(ids):
    need = [i for i in ids if i not in IC]
    for k in range(0, len(need), 200):
        for p in get("https://icite.od.nih.gov/api/pubs?pmids=" + ",".join(need[k:k + 200]))["data"]:
            IC[str(p["pmid"])] = p
    return [IC[i] for i in ids if i in IC]


def summaries(ids):
    need = [i for i in ids if i not in SM]
    for k in range(0, len(need), 200):
        SM.update(get(EU + "esummary.fcgi", urllib.parse.urlencode(
            {"db": "pubmed", "retmode": "json", "id": ",".join(need[k:k + 200])}).encode())["result"])


def rank(ids):
    ps, now = icite(ids), time.localtime().tm_year
    cites = lambda p: p.get("citation_count") or 0
    rcr = lambda p: p.get("relative_citation_ratio") or cites(p) / max(1, now - int(p["year"]) + 1) / 5
    a = {p["pmid"]: i for i, p in enumerate(sorted(ps, key=lambda p: -cites(p)))}
    b = {p["pmid"]: i for i, p in enumerate(sorted(ps, key=lambda p: -rcr(p)))}
    return [str(p["pmid"]) for p in sorted(ps, key=lambda p: a[p["pmid"]] + b[p["pmid"]])]


clean = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", html.unescape(t or "")))).strip()
clean = (lambda f: lambda t: re.sub(r"^\[(.*)\]\.?$", r"\1", f(t)))(clean)
STOP = set("the and for with from after into versus during its was are not than other another between most".split())


CR_FILE = pathlib.Path(__file__).with_name("doi_cache.json")
CR = json.loads(CR_FILE.read_text()) if CR_FILE.exists() else {}
norm = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())


pubmed_doi = lambda m: next((x["value"] for x in m.get("articleids", []) if x["idtype"] == "doi"), "")


def recover_dois(ids):
    """DOIs for papers PubMed lists without one: OpenAlex by PMID, kept only if Crossref agrees on title and on page or year."""
    need = [i for i in ids if i in SM and i not in CR and not pubmed_doi(SM[i]) and not (IC.get(i) or {}).get("doi")]
    for k in range(0, len(need), 50):
        for x in get("https://api.openalex.org/works?per-page=50&select=doi,ids&filter=pmid:" + "|".join(need[k:k + 50]))["results"]:
            pid, doi = x["ids"]["pmid"].split("/")[-1], (x["doi"] or "").replace("https://doi.org/", "")
            if not doi or pid not in need: continue
            m, first = SM[pid], lambda s: re.match(r"\w*", s or "").group(0).lower()
            try:
                c = get("https://api.crossref.org/works/" + urllib.parse.quote(doi), tries=2)["message"]
            except Exception as ex:
                print("   not verified, DOI left blank:", pid, doi, ex); continue
            t, u = norm(clean((c.get("title") or [""])[0])), norm(clean(m["title"]))
            y = (c.get("issued", {}).get("date-parts") or [[0]])[0][0] or 0
            same = len(t) > 15 and (u.startswith(t[:50]) or t.startswith(u[:50]))
            page = first(m.get("pages")) and first(m.get("pages")) == first(c.get("page"))
            if same and page: CR[pid] = doi
            else: print("   DOI rejected:", pid, doi, "| title", same, "page", page, "year", y, m["pubdate"][:4])
        for i in need[k:k + 50]: CR.setdefault(i, "")
        CR_FILE.write_text(json.dumps(CR))


def landmark(words, year):
    w = [x for x in re.findall(r"[A-Za-z0-9*:'-]+", words) if len(x) > 2 and x.lower() not in STOP]
    ids = search(" AND ".join(f'"{x}"[ti]' for x in w) + f" AND {year-1}:{year+1}[dp]", 20)
    if not ids:   # acronyms / author names may sit outside the title
        ids = search(" AND ".join(f'"{x}"[tw]' for x in w) + f" AND {year-1}:{year+1}[dp]", 20)
    summaries(ids)
    bad = {"Comment", "Letter", "Editorial", "Published Erratum"}
    ids = [i for i in ids if not bad & set(SM[i].get("pubtype", [])) and "protocol" not in SM[i]["title"].lower()] or ids
    return max(ids, key=lambda i: (IC.get(i) or (icite([i]) or [{}])[0]).get("citation_count") or 0) if ids else None


CAPS = {"lithium": {"observational": 250, "narrative review": 60}}


def build(drug, old):
    cap = {**CAP, **CAPS.get(drug, {})}
    T = THEMES / drug
    out = T / "papers.csv"
    if out.exists() and any(r.get("downloaded") for r in csv.DictReader(open(out))):
        print("SKIP", drug, "list already has downloaded papers"); return
    name = LI if drug == "lithium" else f"{drug}[ti]"
    tiab = f"({LI.replace('lithium[ti]', 'lithium[tiab]')})" if drug == "lithium" else f"{drug}[tiab]"
    found = {"review": search(f"({name}) AND {SR} {NOT}")}
    found["trial"] = search(f"({name}) AND randomized controlled trial[pt] {NOT}")
    found["class review"] = search(f"{tiab} AND {CLASS} AND {SR} {NOT}")
    found["observational"] = search(f"({name}) AND {OBS} {NOT}")
    found["narrative review"] = search(f"({name}) AND review[pt] {NOT}")
    if len(set(sum((found[k] for k in ("review", "trial", "observational")), []))) < 200:
        found["other human study"] = search(f"({name}) AND humans[mh] {NOT}")
    print(f"\n### {drug}", {k: len(v) for k, v in found.items()}, flush=True)

    rows, seen, nodoi, retr = [], {}, [], 0
    def add(pid, typ, why, prio=False):
        m, p = SM.get(pid, {}), IC.get(pid, {})
        pt = set(m.get("pubtype", []))
        title = clean(m.get("title") or p.get("title"))
        doi = next((x["value"] for x in m.get("articleids", []) if x["idtype"] == "doi"), "") or p.get("doi") or ""
        doi = doi.strip()
        if pid in EXCLUDE or pid in seen or not title or (not why.startswith("Landmark") and OFF.search(title)):
            return None
        doi = doi or CR.get(pid, "")
        key = doi.lower() or pid
        if key in seen or pid in seen or not title:
            return None
        landm = why.startswith("Landmark")
        if not landm and (OFF.search(title) or "Retraction Notice" in pt or "Retraction of Publication" in pt or title.lower().startswith(("retraction", "correction", "erratum", "withdrawn"))):
            return None
        if typ in ("trial", "observational", "other human study") and re.search(r"meta-analy|systematic review", title, re.I):
            typ, why = "review", f"Systematic review or meta-analysis of {drug}"
        if typ == "observational" and not landm:
            if re.search(r"placebo|double-blind", title, re.I) and "Review" not in pt:
                typ, why = "trial", f"Controlled trial of {drug} (not tagged as randomized in PubMed)"
            elif "Review" in pt:
                typ, why = "narrative review", f"Narrative review of {drug}"
            elif any("Clinical Trial" in x for x in pt):
                typ, why = "trial", f"Open or non-randomized trial of {drug}"
        if not landm and typ not in ("review", "class review") and LAB.search(title):
            return None
        g = next((g for g, rx in GROUPS if re.search(rx, title, re.I)), "Other")
        if typ == "class review" and g not in MAIN[drug]:
            return None
        sp = any(re.search(rx, title, re.I) and h not in (HOME.get(drug) or ()) for rx, h in SPECIAL.items())
        r = dict(downloaded="", DOI=doi, title=title, why_included=why, status="retracted" if "Retracted Publication" in pt else "",
                 priority="yes" if prio else "", group=g, medication=drug, type=typ, special_population="yes" if sp else "",
                 year=(m.get("pubdate") or str(p.get("year", "")))[:4], citations=p.get("citation_count", ""), pmid=pid,
                 pmcid=next((x["value"] for x in m.get("articleids", []) if x["idtype"] == "pmc"), ""), files="",
                 file_note="already in antidepressants-anxiety/papers" if doi.lower() in old else "" if doi else "no DOI: find by PMID")
        seen[key] = seen[pid] = r
        rows.append(r)
        nodoi.append(r) if not doi else None
        return r

    for words, year, why in LM[drug]:
        pid = landmark(words, year)
        if not pid:
            print("  LANDMARK NOT FOUND:", words, year); continue
        icite([pid]); summaries([pid]); recover_dois([pid])
        pt = " ".join(SM[pid].get("pubtype", [])) + " " + SM[pid]["title"]
        typ = "review" if re.search(r"meta-analy|systematic review|cochrane", pt + SM[pid].get("source", ""), re.I) else \
              "trial" if re.search("randomi[sz]ed controlled|clinical trial", pt, re.I) else "observational"
        add(pid, typ, "Landmark or disputed: " + why, True)
        print("  L", year, "->", SM[pid]["pubdate"][:4], SM[pid]["source"], "|", clean(SM[pid]["title"])[:120])
    WHY = {"review": f"Systematic review or meta-analysis of {drug}", "class review": f"Systematic review covering {drug} among other treatments",
           "trial": f"Randomized trial of {drug}", "observational": OBS_WHY.format(drug),
           "narrative review": f"Highly cited narrative review of {drug}", "other human study": f"Other human study of {drug}"}
    if drug in SPARSE:
        extra = set(found["trial"]) | set(found["observational"])
        found["trial mention"] = [i for i in search(f"{tiab} AND randomized controlled trial[pt] {NOT}") if i not in extra]
        found["observational mention"] = [i for i in search(f"{tiab} AND {OBS} {NOT}") if i not in extra]
        WHY.update({"trial mention": f"Randomized trial that includes {drug}", "observational mention": f"Observational or safety study that includes {drug}"})
    pla = set(search(f"({name}) AND randomized controlled trial[pt] AND placebo[tiab] {NOT}"))
    for typ in ("review", "class review", "trial", "observational", "narrative review", "other human study", "trial mention", "observational mention"):
        ids = rank(found.get(typ, []))
        ids = ids[: cap[typ] * 2] if typ in cap else ids
        summaries(ids); recover_dois(ids)
        # keep only the newest version of each Cochrane review
        newest = {}
        for i in ids:
            d = next((x["value"] for x in SM.get(i, {}).get("articleids", []) if x["idtype"] == "doi"), "")
            c = re.search(r"14651858\.(CD\d+)", d, re.I)
            if c: newest.setdefault(c.group(1).upper(), []).append((SM[i].get("sortpubdate", ""), i))
        stale = {i for v in newest.values() for _, i in sorted(v)[:-1]}
        n = k = 0
        for i in ids:
            if i in stale or n >= cap.get(typ, 10**9): continue
            why = f"Placebo-controlled trial of {drug}" if typ == "trial" and i in pla else WHY[typ]
            r = add(i, typ.replace(" mention", ""), why)
            if r:
                n += 1
                if k < PRIO.get(typ, 0) and not r["status"] and r["group"] != "Pharmacology and interactions" and (int(r["citations"] or 0) > 0):
                    r["priority"] = "yes"; k += 1
    rows.sort(key=lambda r: not r["priority"])
    for d in ("papers", "results"): (T / d).mkdir(parents=True, exist_ok=True)
    if not (T / "SUMMARY.md").exists(): shutil.copy(THEMES / "_template/SUMMARY.md", T)
    shutil.copy(OLD / "results/mark_downloaded.py", T / "results")
    def write(f, rs):
        with open(f, "w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rs)
    write(out, rows)
    print("  TOTAL", len(rows), "priority", sum(bool(r["priority"]) for r in rows), dict(Counter(r["type"] for r in rows)),
          "| no DOI", len(nodoi), "| retracted", [r["title"][:70] for r in rows if r["status"]], flush=True)


if __name__ == "__main__":
    old = {r["DOI"].lower() for r in csv.DictReader(open(OLD / "papers.csv")) if r["downloaded"]}
    for d in sys.argv[1:] or LM:
        build(d, old)
