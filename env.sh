# source ~/metascience/env.sh   (zsh or bash)
export MSO_HOME="$HOME/metascience"
export PATH="$MSO_HOME/bin:$MSO_HOME/.venv/bin:$PATH"
export RNGDETECT_INDEX="$MSO_HOME/data/rng-index"
export METASCIENCE_NO_DB_PUSH=1                          # results saved as files; remove if you set up Postgres
export DYLD_FALLBACK_LIBRARY_PATH="/opt/homebrew/lib:/usr/local/lib:/usr/lib"  # lets WeasyPrint make report.pdf
if [ -f "$MSO_HOME/.env" ]; then set -a; . "$MSO_HOME/.env"; set +a; fi
