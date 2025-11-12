import textworld
from textworld import GameMaker
from textworld.generator.game import Quest, Event
import os
M = GameMaker()
kitchen = M.new_room("Kitchen")
living_room = M.new_room("Living Room")
corridor = M.connect(living_room.east, kitchen.west)
# livingroom_kitchen_door = M.new(type='d', name='wooden door')
# livingroom_kitchen_door.add_property("open")
M.set_player(living_room)

#design of living room
table = M.new(type='s',name='table')

closet = M.new(type = 'c',name  = 'closet')


mug = M.new(type='o', name='mug')

apple = M.new(type='f', name='apple')
# flashlight = M.new(type='o', name='flashlight')
# table.add(flashlight)
newspaper = M.new(type='o', name='newspaper')
hat = M.new(type='o', name='hat')
pencil= M.new(type='o', name='pencil')
table.add(mug,apple,newspaper,hat,pencil)
tv = M.new(type='o', name='tv')
couch = M.new(type='s', name='couch')
trunk = M.new(type = 'c',name = 'antique trunk')
tvstand = M.new(type='s',name='tv stand')
tvstand.add(tv)
living_room.add(table,closet,tvstand,couch,trunk)

#design of kitchen
cabinet = M.new(type='c',name='cabinet')
plate = M.new(type='o', name='plate')
cabinet.add(plate)


refrigerator = M.new(type='c',name='refrigerator')

diningtable = M.new(type='s',name='dining table')
vase= M.new(type='o', name='flower vase')
diningtable.add(vase)
counter = M.new(type='s', name='counter')
stove = M.new(type='s', name='stove')
pan = M.new(type='o', name='pan')
stove.add(pan)
kitchen_island = M.new(type='s', name='kitchen island')
blender = M.new(type='o', name='blender')

toaster = M.new(type='o', name='toaster')
counter.add(blender,toaster)

milk = M.new(type='f', name='milk')
refrigerator.add(milk)
diningchair = M.new(type='s',name='dining chair')
coat = M.new(type = 'o',name = 'coat')
diningchair.add(coat)
kitchen.add(cabinet,refrigerator,diningtable,counter,stove,diningchair)
for container in M.findall(type='c'):
    container.add_property("closed")

foods = M.findall(type='f')
for food in foods:
    food.add_property("edible")

walkthrough = []
quests = []
walkthrough.append('take mug from table')
walkthrough.append('take apple from the table')

# walkthrough.append('open wooden door')
walkthrough.append('go east')
walkthrough.append('open cabinet')
walkthrough.append('put mug inside cabinet')
walkthrough.append('close cabinet')
walkthrough.append('open refrigerator')
walkthrough.append('put apple inside refrigerator')
walkthrough.append('close refrigerator')
walkthrough.append('take coat from dining chair')
walkthrough.append('go west')
walkthrough.append('open closet')
walkthrough.append('put coat inside closet')
walkthrough.append('take hat form table')
walkthrough.append('put hat inside closet')
walkthrough.append('close closet')

quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", mug, M.inventory)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", apple, M.inventory)})
            ])
        )

quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", hat, M.inventory)})
            ])
        )

# quests.append(
#             Quest(win_events=[
#                 Event(conditions={M.new_fact("open", livingroom_kitchen_door)})
#             ])
#         )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("open", cabinet)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("open", refrigerator)})
            ])
        )

quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", coat, M.inventory)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("open", closet)})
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
                Event(conditions={M.new_fact("in", coat, closet)})
            ])
        )
quests.append(
            Quest(win_events=[
                Event(conditions={M.new_fact("in", hat, closet)})
            ])
        )

quests.append(
        Quest(fail_events=[
            Event(conditions={M.new_fact("eaten", apple)})
        ])
    )
M.quests = quests

# M.render('true')

objective  = "The house needs to be spic and span. Need to put away things in its place"
note = M.new(type='o', name='note', desc=objective)
# M.add_distractors(4)
table.add(note)
M.new_quest_using_commands(walkthrough)
# game = M.build()
# game.main_quest = M.new_quest_using_commands(walkthrough)
# game.change_grammar(game.grammar)

filename = 'games/project_cleanup_11quest_2.ulx'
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
# M.render('true')
# quest = M.record_quest()
# > take mug from table
# > go east
# > open cabinet
# > put mug inside cabinet
# > quit
# > yes
# M.test()