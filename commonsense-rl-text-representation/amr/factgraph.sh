# FactGraph
sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/FactGraph_jamr.out \
-err logs/FactGraph_jamr.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/workspace/transition-amr-parser/AMRs/all_texts_for_amr.txt 0 jamr"
