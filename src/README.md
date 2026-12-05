# src

`hivemind.py` holds the shared code: loading the ratings parquet, the sha256 split into development and evaluation queries, rating entropy, perplexity scoring with the chat template (full sequence and response only), within-query Spearman and the cluster bootstrap. `ROOT` sets the path of the shared cache that holds the parquet and the model; it is the office-laptop path and the file is sealed, so a run elsewhere must recreate that path or record the change as a deviation.
