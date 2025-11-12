from textworld import GameMaker
from textworld.generator.game import Quest, Event
import os
M = GameMaker()
kitchen = M.new_room("Kitchen")
M.set_player(kitchen)

#design of kitchen

cabinet = M.new(type='c',name='cabinet')
plate = M.new(type='o', name='plate')



refrigerator = M.new(type='c',name='refrigerator')

diningtable = M.new(type='s',name='dining table')
vase= M.new(type='o', name='flower vase')
apple = M.new(type='f', name='apple')

diningtable.add(vase,plate)
counter = M.new(type='s', name='counter')
stove = M.new(type='s', name='stove')
pan = M.new(type='o', name='pan')
stove.add(pan)
mug = M.new(type='o', name='mug')
kitchen_island = M.new(type='s', name='kitchen island')
kitchen_island.add(mug)
blender = M.new(type='o', name='blender')

toaster = M.new(type='o', name='toaster')
milk = M.new(type='f', name='milk')
counter.add(blender,toaster,milk)



diningchair = M.new(type='s',name='dining chair')
coat = M.new(type = 'o',name = 'coat')
diningchair.add(apple)
kitchen.add(cabinet,refrigerator,diningtable,counter,stove,diningchair,kitchen_island)

for container in M.findall(type='c'):
    container.add_property("closed")

foods = M.findall(type='f')
for food in foods:
    food.add_property("edible")

walkthrough = []
quests = []
walkthrough.append('take plate from the dining table')
walkthrough.append('open cabinet')
walkthrough.append('put plate inside cabinet')
walkthrough.append('take mug from the kitchen island')
walkthrough.append('put mug inside cabinet')
walkthrough.append('close cabinet')

walkthrough.append('take apple from the dining chair')
walkthrough.append('open refrigerator')
walkthrough.append('put apple inside refrigerator')
walkthrough.append('take milk from the counter')
walkthrough.append('put milk inside refrigerator')
walkthrough.append('close refrigerator')


quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", plate, M.inventory)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", mug, M.inventory)})
            ])
        )

quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("open", cabinet)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", apple, M.inventory)})
            ])
        )


quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", milk, M.inventory)})
            ])
        )


quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("open", refrigerator)})
            ])
        )

quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", mug, cabinet)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", apple, refrigerator)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", plate, cabinet)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", milk, refrigerator)})
            ])
        )
quests.append(
        Quest(fail_events=[
            Event(conditions={M.new_fact("eaten", apple)})
        ])
    )
M.quests = quests

objective  = "The kitchen needs to be spic and span. Need to put away things in its place"
# note = M.new(type='o', name='note', desc=objective)
# M.add_distractors(4)
# diningtable.add(note)
M.new_quest_using_commands(walkthrough)
# game = M.build()
# game.main_quest = M.new_quest_using_commands(walkthrough)
# game.change_grammar(game.grammar)

filename = 'games/kitchen_cleanup_10quest_1.ulx'
# while True:
#     if not os.path.isfile(filename + index + '.pdf'):
#         results_ofile = filename + index + '.pdf'
#
#         break
#     else:
#         if index:
#             index = '(' + str(int(index[1:-1]) + 1) + ')'  # Append 1 to number in brackets
#         else:
#             index = '(1)'
#         pass  # Go and try create file again

M.compile(filename)
M.test()