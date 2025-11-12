# name=$1
sent_type=$1
# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out log_bulk_amr_${name}.out -err log_bulk_amr_${name}.err " python batch_amr_generation.py $name"

# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out log_bulk_amr_${name}_sent.out -err log_bulk_amr_${name}_sent.err " python batch_amr_generation.py $name"


# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out log_bulk_amr_${name}_sent_${sent_type}.out -err log_bulk_amr_${name}_sent_${sent_type}.err " python batch_amr_generation.py $name $sent_type"


# for name in 0 1 2 3 4 5 6 7 8 9
# do
#     sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out log_bulk_amr_${name}_sent_${sent_type}.out -err log_bulk_amr_${name}_sent_${sent_type}.err "python batch_amr_generation.py $name $sent_type"
# done

# for name in {10..31}
# do
#     sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/log_bulk_amr_${name}_sent_${sent_type}.out -err logs/log_bulk_amr_${name}_sent_${sent_type}.err "python batch_amr_generation.py $name $sent_type"
# done

# cnn_dailymail
dataset='cnn_dailymail'
for chunk_id in {0..1}
do
    sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/log_bulk_amr_${chunk_id}_sent_${sent_type}_dataset_${dataset}.out -err logs/log_bulk_amr_${chunk_id}_sent_${sent_type}_dataset_${dataset}.err "python batch_amr_generation.py $chunk_id $sent_type ${dataset} jamr"
done

# Xsum
dataset='xsum'
for chunk_id in {0..1}
do
    sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/log_bulk_amr_${chunk_id}_sent_${sent_type}_dataset_${dataset}.out -err logs/log_bulk_amr_${chunk_id}_sent_${sent_type}_dataset_${dataset}.err "python batch_amr_generation.py $chunk_id $sent_type ${dataset} jamr"
done


# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out test.out python -c "import torch; print('CUDA: ', torch.cuda.is_available())"