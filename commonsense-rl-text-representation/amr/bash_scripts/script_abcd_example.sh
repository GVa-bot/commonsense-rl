# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/abcd_text.out -err logs/abcd_text.err "python batch_amr_generation_from_txt.py ./data/abcd_text.txt"

# sb_sub -q x86_24h -require v100 -mem 30g -cores 1+1 -out logs/abcd_BART_text.out -err logs/abcd_BART_text.err "python batch_amr_generation_from_txt.py ./data/abcd_BART_summary.txt"


# sb_sub -q x86_24h -mem 30g -cores 1+0 -out logs/abcd_text.out -err logs/abcd_text.err "python batch_amr_generation_from_txt.py ./data/abcd_text.txt 1"

# sb_sub -q x86_24h -mem 30g -cores 1+0 -out logs/abcd_BART_text.out -err logs/abcd_BART_text.err "python batch_amr_generation_from_txt.py ./data/abcd_BART_summary.txt 0"

sb_sub -q x86_24h -mem 30g -cores 1+0 -out logs/debug_test_jamr.out -err logs/debug_test_jamr.err \
"python batch_amr_generation_from_txt.py ./data/test.txt 0 jamr"


sb_sub -q x86_24h -mem 30g -cores 1+0 -out logs/debug_test_manual.out -err logs/debug_test_manual.err \
"python batch_amr_generation_from_txt.py ./data/test.txt 0 manual"

# sb_sub -q x86_24h -mem 30g -cores 1+0 -out logs/debug_test_cleaned.out -err logs/debug_test_cleaned.err "python batch_amr_generation_from_txt.py ./data/test_cleaned_string.txt 0"

