from transition_amr_parser.parse import AMRParser
import spacy

if __name__ == "__main__":
    checkpoint = "DATA/AMR2.0/models/exp_cofill_o8.3_act-states_RoBERTa-large-top24/_act-pos-grh_vmask1_shiftpos1_ptr-lay6-h1_grh-lay123-h2-allprev_1in1out_cam-layall-h2-abuf/ep60-seed44/checkpoint_wiki.smatch_best1.pt"
    parser = AMRParser.from_checkpoint(checkpoint)
    annotations = parser.parse_sentences([['He', 'drives', 'carelessly'], ['The', 'boy', 'travels'], 
                                            ['He', 'visits', 'places'], ['The', 'man', 'repeats', 'himself', 'endlessly'],
                                            ['She', 'sees', 'the', 'goal', 'clearly']
                                         ])
    # Penman notation
    print(''.join(annotations[0][1]))

    for i, a in enumerate(annotations[0]):
        print(i, ''.join(a))