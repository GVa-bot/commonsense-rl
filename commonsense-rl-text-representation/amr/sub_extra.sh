# Xsum
# dataset='cnn_dailymail'
# name=32

# declare -a diff_levels=("/dccstor/nsllm/research/dmahaja/output/output_FASUM/CNNDM/FASum.txt" \
# "/dccstor/nsllm/research/dmahaja/output/output_FASUM/CNNDM/FASum_FC.txt" \
# "/dccstor/nsllm/research/dmahaja/output/output_FASUM/XSum/FASum.txt" \
# "/dccstor/nsllm/research/dmahaja/output/output_FASUM/XSum/FASum_FC.txt" \
# "/dccstor/nsllm/research/dmahaja/output/output_FASUM/CNNDM/CNNDM_groundtruth_summary.txt"
# BART/PEGASUS
# /dccstor/nsllm/research/dmahaja/output/output_bart_large_cnn/generated_predictions.txt
# /dccstor/nsllm/research/dmahaja/output/output_pegasus_cnn/generated_predictions.txt
# /dccstor/nsllm/research/dmahaja/output/output_bart_large_xsum/generated_predictions.txt
# /dccstor/nsllm/research/dmahaja/output/output_pegasus_xsum/generated_predictions.txt)


# # FASUM/FC (Xsum)
sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/XSum_FASum.out \
-err logs/XSum_FASum.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_FASUM/XSum/FASum.txt 0"

sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/XSum_FASum_FC.out \
-err logs/XSum_FASum_FC.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_FASUM/XSum/FASum_FC.txt 0"

# # GT (CNNDM/Xsum)
sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/CNNDM_gt.out \
-err logs/CNNDM_gt.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_FASUM/CNNDM/CNNDM_groundtruth_summary.txt 0"

sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/Xsum_gt.out \
-err logs/Xsum_gt.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_FASUM/XSum/XSum_groundtruth_summary.txt 0"

# FASUM/FC (CNNDM)
sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out \
logs/CNNDM_FASum.out \
-err logs/CNNDM_FASum.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_FASUM/CNNDM/FASum.txt 0"

sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out \
logs/CNNDM_FASum_FC.out \
-err logs/CNNDM_FASum_FC.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_FASUM/CNNDM/FASum_FC.txt 0"

# BART (CNNDM/Xsum)
sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/CNNDM_BART.out \
-err logs/CNNDM_BART.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_bart_large_cnn/generated_predictions.txt 0"

sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/Xsum_BART.out \
-err logs/Xsum_BART.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_bart_large_xsum/generated_predictions.txt 0"

# PEGASUS (CNNDM/Xsum)
sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/CNNDM_PEGASUS.out \
-err logs/CNNDM_PEGASUS.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_pegasus_cnn/generated_predictions.txt 0"

sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 \
-out logs/XSum_PEGASUS.out \
-err logs/XSum_PEGASUS.err \
"python batch_amr_generation_from_txt.py /dccstor/nsllm/research/dmahaja/output/output_pegasus_xsum/generated_predictions.txt 0"


# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/extra_log_bulk_amr_${name}_sent_references_dataset_${dataset}.out -err logs/extra_log_bulk_amr_${name}_sent_references_dataset_${dataset}.err "python batch_amr_generation_extra_amr.py 0 references cnn_dailymail 32"


# dataset='xsum'
# name=23
# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/extra_log_bulk_amr_${name}_sent_articles_dataset_${dataset}.out -err logs/extra_log_bulk_amr_${name}_sent_articles_dataset_${dataset}.err "python batch_amr_generation_extra_amr.py 0 articles xsum 23"

# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/extra_log_bulk_amr_${name}_sent_references_dataset_${dataset}.out -err logs/extra_log_bulk_amr_${name}_sent_references_dataset_${dataset}.err "python batch_amr_generation_extra_amr.py 0 references xsum 23"
