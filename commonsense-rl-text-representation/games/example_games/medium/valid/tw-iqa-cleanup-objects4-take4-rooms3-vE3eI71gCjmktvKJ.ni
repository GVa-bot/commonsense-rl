Use MAX_STATIC_DATA of 500000.
When play begins, seed the random-number generator with 1234.

container is a kind of thing.
door is a kind of thing.
object-like is a kind of thing.
supporter is a kind of thing.
food is a kind of object-like.
key is a kind of object-like.
a thing can be drinkable. a thing is usually not drinkable. a thing can be cookable. a thing is usually not cookable. a thing can be damaged. a thing is usually not damaged. a thing can be sharp. a thing is usually not sharp. a thing can be cuttable. a thing is usually not cuttable. a thing can be a source of heat. Type of cooking is a kind of value. The type of cooking are raw, grilled, roasted and fried. a thing can be needs cooking. Type of cutting is a kind of value. The type of cutting are uncut, sliced, diced and chopped.
containers are openable, lockable and fixed in place. containers are usually closed.
door is openable and lockable.
object-like is portable.
supporters are fixed in place.
A room has a text called internal name.


The carrying capacity of the player is 0.


The r_1 and the r_0 and the r_2 are rooms.

The internal name of r_1 is "bedroom".
The printed name of r_1 is "-= Bedroom =-".
The bedroom part 0 is some text that varies. The bedroom part 0 is "You are in a bedroom. A typical one.

 [if c_2 is locked]A locked[else if c_2 is open]An open[otherwise]A closed[end if]".
The bedroom part 1 is some text that varies. The bedroom part 1 is " wardrobe is right there by you.[if c_2 is open and there is something in the c_2] The wardrobe contains [a list of things in the c_2].[end if]".
The bedroom part 2 is some text that varies. The bedroom part 2 is "[if c_2 is open and the c_2 contains nothing] The wardrobe is empty! What a waste of a day![end if]".
The bedroom part 3 is some text that varies. The bedroom part 3 is " You make out a chest of drawers.[if c_6 is open and there is something in the c_6] The chest of drawers contains [a list of things in the c_6]. There's something strange about this thing being here, but you don't have time to worry about that now.[end if]".
The bedroom part 4 is some text that varies. The bedroom part 4 is "[if c_6 is open and the c_6 contains nothing] The chest of drawers is empty! This is the worst thing that could possibly happen, ever![end if]".
The bedroom part 5 is some text that varies. The bedroom part 5 is " You see a bed! [if there is something on the s_1]On the bed you see [a list of things on the s_1].[end if]".
The bedroom part 6 is some text that varies. The bedroom part 6 is "[if there is nothing on the s_1]Looks like someone's already been here and taken everything off it, though.[end if]".
The bedroom part 7 is some text that varies. The bedroom part 7 is " What's that over there? It looks like it's a desk chair. The desk chair is ordinary.[if there is something on the s_10] On the desk chair you can make out [a list of things on the s_10].[end if]".
The bedroom part 8 is some text that varies. The bedroom part 8 is "[if there is nothing on the s_10] The desk chair appears to be empty.[end if]".
The bedroom part 9 is some text that varies. The bedroom part 9 is " You see a dark carpet. [if there is something on the s_12]You see [a list of things on the s_12] on the dark carpet.[end if]".
The bedroom part 10 is some text that varies. The bedroom part 10 is "[if there is nothing on the s_12]But there isn't a thing on it.[end if]".
The bedroom part 11 is some text that varies. The bedroom part 11 is " Look out! It's a- oh, never mind, it's just a desk. [if there is something on the s_14]On the desk you see [a list of things on the s_14].[end if]".
The bedroom part 12 is some text that varies. The bedroom part 12 is "[if there is nothing on the s_14]The desk appears to be empty. You swear loudly.[end if]".
The bedroom part 13 is some text that varies. The bedroom part 13 is " You make out a nightstand. The nightstand is usual.[if there is something on the s_2] On the nightstand you see [a list of things on the s_2].[end if]".
The bedroom part 14 is some text that varies. The bedroom part 14 is "[if there is nothing on the s_2] Looks like someone's already been here and taken everything off it, though. This always happens![end if]".
The bedroom part 15 is some text that varies. The bedroom part 15 is " You smell an interesting smell, and follow it to a dressing table. You shudder, but continue examining the dressing table. [if there is something on the s_4]You see [a list of things on the s_4] on the dressing table.[end if]".
The bedroom part 16 is some text that varies. The bedroom part 16 is "[if there is nothing on the s_4]The dressing table appears to be empty. This always happens![end if]".
The bedroom part 17 is some text that varies. The bedroom part 17 is "

There is an exit to the west. Don't worry, there is no door.".
The description of r_1 is "[bedroom part 0][bedroom part 1][bedroom part 2][bedroom part 3][bedroom part 4][bedroom part 5][bedroom part 6][bedroom part 7][bedroom part 8][bedroom part 9][bedroom part 10][bedroom part 11][bedroom part 12][bedroom part 13][bedroom part 14][bedroom part 15][bedroom part 16][bedroom part 17]".

The r_0 is mapped west of r_1.
The internal name of r_0 is "corridor".
The printed name of r_0 is "-= Corridor =-".
The corridor part 0 is some text that varies. The corridor part 0 is "Well, here we are in the corridor.

 You make out a shoe cabinet. Huh, weird.[if c_4 is open and there is something in the c_4] The shoe cabinet contains [a list of things in the c_4].[end if]".
The corridor part 1 is some text that varies. The corridor part 1 is "[if c_4 is open and the c_4 contains nothing] Empty! What kind of nightmare TextWorld is this?[end if]".
The corridor part 2 is some text that varies. The corridor part 2 is " You see a key holder. The key holder is standard.[if there is something on the s_11] On the key holder you can make out [a list of things on the s_11].[end if]".
The corridor part 3 is some text that varies. The corridor part 3 is "[if there is nothing on the s_11] But there isn't a thing on it.[end if]".
The corridor part 4 is some text that varies. The corridor part 4 is " You can see a hat rack. The hat rack is standard.[if there is something on the s_5] On the hat rack you see [a list of things on the s_5].[end if]".
The corridor part 5 is some text that varies. The corridor part 5 is "[if there is nothing on the s_5] But oh no! there's nothing on this piece of trash.[end if]".
The corridor part 6 is some text that varies. The corridor part 6 is " You make out a coat hanger. [if there is something on the s_7]You see [a list of things on the s_7] on the coat hanger.[end if]".
The corridor part 7 is some text that varies. The corridor part 7 is "[if there is nothing on the s_7]But there isn't a thing on it. Aw, here you were, all excited for there to be things on it![end if]".
The corridor part 8 is some text that varies. The corridor part 8 is " You see a gleam over in a corner, where you can see an umbrella stand. [if there is something on the s_8]On the umbrella stand you can see [a list of things on the s_8].[end if]".
The corridor part 9 is some text that varies. The corridor part 9 is "[if there is nothing on the s_8]Unfortunately, there isn't a thing on it.[end if]".
The corridor part 10 is some text that varies. The corridor part 10 is "

There is an exit to the east. Don't worry, there is no door. There is an exit to the north. Don't worry, there is no door.".
The description of r_0 is "[corridor part 0][corridor part 1][corridor part 2][corridor part 3][corridor part 4][corridor part 5][corridor part 6][corridor part 7][corridor part 8][corridor part 9][corridor part 10]".

The r_2 is mapped north of r_0.
The r_1 is mapped east of r_0.
The internal name of r_2 is "kitchen".
The printed name of r_2 is "-= Kitchen =-".
The kitchen part 0 is some text that varies. The kitchen part 0 is "You've come into a standard room. Your mind races to think of what kind of room would be standard. And then it hits you. Of course. You're in the kitchen.

 If you haven't noticed it already, there seems to be something there by the wall, it's a fridge. Now that's what I call TextWorld![if c_0 is open and there is something in the c_0] The fridge contains [a list of things in the c_0]. There's something strange about this thing being here, but you don't have time to worry about that now.[end if]".
The kitchen part 1 is some text that varies. The kitchen part 1 is "[if c_0 is open and the c_0 contains nothing] The fridge is empty! What a waste of a day![end if]".
The kitchen part 2 is some text that varies. The kitchen part 2 is " You see a gleam over in a corner, where you can see a kitchen cupboard.[if c_1 is open and there is something in the c_1] The kitchen cupboard contains [a list of things in the c_1].[end if]".
The kitchen part 3 is some text that varies. The kitchen part 3 is "[if c_1 is open and the c_1 contains nothing] The kitchen cupboard is empty! This is the worst thing that could possibly happen, ever![end if]".
The kitchen part 4 is some text that varies. The kitchen part 4 is " You can see a cutlery drawer. You wonder idly who left that here.[if c_3 is open and there is something in the c_3] The cutlery drawer contains [a list of things in the c_3].[end if]".
The kitchen part 5 is some text that varies. The kitchen part 5 is "[if c_3 is open and the c_3 contains nothing] The cutlery drawer is empty, what a horrible day![end if]".
The kitchen part 6 is some text that varies. The kitchen part 6 is " You see [if c_5 is locked]a locked[else if c_5 is open]an opened[otherwise]a closed[end if]".
The kitchen part 7 is some text that varies. The kitchen part 7 is " dishwasher, which looks standard, close by.[if c_5 is open and there is something in the c_5] The dishwasher contains [a list of things in the c_5].[end if]".
The kitchen part 8 is some text that varies. The kitchen part 8 is "[if c_5 is open and the c_5 contains nothing] The dishwasher is empty! What a waste of a day![end if]".
The kitchen part 9 is some text that varies. The kitchen part 9 is " Look over there! an oven.[if c_7 is open and there is something in the c_7] The oven contains [a list of things in the c_7].[end if]".
The kitchen part 10 is some text that varies. The kitchen part 10 is "[if c_7 is open and the c_7 contains nothing] The oven is empty! This is the worst thing that could possibly happen, ever![end if]".
The kitchen part 11 is some text that varies. The kitchen part 11 is " You make out [if c_8 is locked]a locked[else if c_8 is open]an opened[otherwise]a closed[end if]".
The kitchen part 12 is some text that varies. The kitchen part 12 is " trash can nearby.[if c_8 is open and there is something in the c_8] The trash can contains [a list of things in the c_8].[end if]".
The kitchen part 13 is some text that varies. The kitchen part 13 is "[if c_8 is open and the c_8 contains nothing] The trash can is empty! What a waste of a day![end if]".
The kitchen part 14 is some text that varies. The kitchen part 14 is " You see a gleam over in a corner, where you can see a dining table. The dining table is massive.[if there is something on the s_0] On the dining table you make out [a list of things on the s_0]. It doesn't get more TextWorld than this![end if]".
The kitchen part 15 is some text that varies. The kitchen part 15 is "[if there is nothing on the s_0] Unfortunately, there isn't a thing on it. Oh! Why couldn't there just be stuff on it?[end if]".
The kitchen part 16 is some text that varies. The kitchen part 16 is " You make out a dining chair. I guess it's true what they say, if you're looking for a dining chair, go to TextWorld. [if there is something on the s_13]On the dining chair you make out [a list of things on the s_13].[end if]".
The kitchen part 17 is some text that varies. The kitchen part 17 is "[if there is nothing on the s_13]Looks like someone's already been here and taken everything off it, though.[end if]".
The kitchen part 18 is some text that varies. The kitchen part 18 is " You see a gleam over in a corner, where you can see a counter. [if there is something on the s_3]On the counter you make out [a list of things on the s_3].[end if]".
The kitchen part 19 is some text that varies. The kitchen part 19 is "[if there is nothing on the s_3]Unfortunately, there isn't a thing on it.[end if]".
The kitchen part 20 is some text that varies. The kitchen part 20 is " You hear a noise behind you and spin around, but you can't see anything other than a stove. You wonder idly who left that here. The stove is conventional.[if there is something on the s_6] On the stove you can see [a list of things on the s_6]. It doesn't get more TextWorld than this![end if]".
The kitchen part 21 is some text that varies. The kitchen part 21 is "[if there is nothing on the s_6] But the thing hasn't got anything on it.[end if]".
The kitchen part 22 is some text that varies. The kitchen part 22 is " You smell an interesting smell, and follow it to a ladderback chair. [if there is something on the s_9]You see [a list of things on the s_9] on the ladderback chair.[end if]".
The kitchen part 23 is some text that varies. The kitchen part 23 is "[if there is nothing on the s_9]Looks like someone's already been here and taken everything off it, though.[end if]".
The kitchen part 24 is some text that varies. The kitchen part 24 is "

You don't like doors? Why not try going south, that entranceway is not blocked by one.".
The description of r_2 is "[kitchen part 0][kitchen part 1][kitchen part 2][kitchen part 3][kitchen part 4][kitchen part 5][kitchen part 6][kitchen part 7][kitchen part 8][kitchen part 9][kitchen part 10][kitchen part 11][kitchen part 12][kitchen part 13][kitchen part 14][kitchen part 15][kitchen part 16][kitchen part 17][kitchen part 18][kitchen part 19][kitchen part 20][kitchen part 21][kitchen part 22][kitchen part 23][kitchen part 24]".

The r_0 is mapped south of r_2.

The c_0 and the c_1 and the c_2 and the c_3 and the c_4 and the c_5 and the c_6 and the c_7 and the c_8 are containers.
The c_0 and the c_1 and the c_2 and the c_3 and the c_4 and the c_5 and the c_6 and the c_7 and the c_8 are privately-named.
The o_1 and the o_0 and the o_2 and the o_3 are object-likes.
The o_1 and the o_0 and the o_2 and the o_3 are privately-named.
The r_1 and the r_0 and the r_2 are rooms.
The r_1 and the r_0 and the r_2 are privately-named.
The s_0 and the s_1 and the s_10 and the s_11 and the s_12 and the s_13 and the s_14 and the s_2 and the s_3 and the s_4 and the s_5 and the s_6 and the s_7 and the s_8 and the s_9 are supporters.
The s_0 and the s_1 and the s_10 and the s_11 and the s_12 and the s_13 and the s_14 and the s_2 and the s_3 and the s_4 and the s_5 and the s_6 and the s_7 and the s_8 and the s_9 are privately-named.
The slot_0 and the slot_1 and the slot_2 and the slot_3 and the slot_4 and the slot_5 and the slot_6 and the slot_7 are things.
The slot_0 and the slot_1 and the slot_2 and the slot_3 and the slot_4 and the slot_5 and the slot_6 and the slot_7 are privately-named.

The description of c_0 is "The [noun] looks sturdy. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to crack open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_0 is "fridge".
Understand "fridge" as c_0.
The c_0 is in r_2.
The c_0 is open.
The description of c_1 is "The [noun] looks towering. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to bash open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_1 is "kitchen cupboard".
Understand "kitchen cupboard" as c_1.
Understand "kitchen" as c_1.
Understand "cupboard" as c_1.
The c_1 is in r_2.
The c_1 is open.
The description of c_2 is "The [noun] looks sturdy. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_2 is "wardrobe".
Understand "wardrobe" as c_2.
The c_2 is in r_1.
The c_2 is open.
The description of c_3 is "The [noun] looks noble. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_3 is "cutlery drawer".
Understand "cutlery drawer" as c_3.
Understand "cutlery" as c_3.
Understand "drawer" as c_3.
The c_3 is in r_2.
The c_3 is open.
The description of c_4 is "The [noun] looks robust. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to break open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_4 is "shoe cabinet".
Understand "shoe cabinet" as c_4.
Understand "shoe" as c_4.
Understand "cabinet" as c_4.
The c_4 is in r_0.
The c_4 is open.
The description of c_5 is "The [noun] looks stuffy. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_5 is "dishwasher".
Understand "dishwasher" as c_5.
The c_5 is in r_2.
The c_5 is open.
The description of c_6 is "The [noun] looks robust. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_6 is "chest of drawers".
Understand "chest of drawers" as c_6.
Understand "chest" as c_6.
Understand "drawers" as c_6.
The c_6 is in r_1.
The c_6 is open.
The description of c_7 is "The [noun] looks durable. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_7 is "oven".
Understand "oven" as c_7.
The c_7 is in r_2.
The c_7 is open.
The description of c_8 is "The [noun] looks manageable. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to crack open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_8 is "trash can".
Understand "trash can" as c_8.
Understand "trash" as c_8.
Understand "can" as c_8.
The c_8 is in r_2.
The c_8 is open.
The description of o_1 is "The [noun] would seem to be to fit in here".
The printed name of o_1 is "clean brown T-shirt".
Understand "clean brown T-shirt" as o_1.
Understand "clean" as o_1.
Understand "brown" as o_1.
Understand "T-shirt" as o_1.
The o_1 is in r_1.
The description of s_0 is "The [noun] is wobbly.".
The printed name of s_0 is "dining table".
Understand "dining table" as s_0.
Understand "dining" as s_0.
Understand "table" as s_0.
The s_0 is in r_2.
The description of s_1 is "The [noun] is balanced.".
The printed name of s_1 is "bed".
Understand "bed" as s_1.
The s_1 is in r_1.
The description of s_10 is "The [noun] is stable.".
The printed name of s_10 is "desk chair".
Understand "desk chair" as s_10.
Understand "desk" as s_10.
Understand "chair" as s_10.
The s_10 is in r_1.
The description of s_11 is "The [noun] is an unstable piece of garbage.".
The printed name of s_11 is "key holder".
Understand "key holder" as s_11.
Understand "key" as s_11.
Understand "holder" as s_11.
The s_11 is in r_0.
The description of s_12 is "The [noun] is stable.".
The printed name of s_12 is "dark carpet".
Understand "dark carpet" as s_12.
Understand "dark" as s_12.
Understand "carpet" as s_12.
The s_12 is in r_1.
The description of s_13 is "The [noun] is undependable.".
The printed name of s_13 is "dining chair".
Understand "dining chair" as s_13.
Understand "dining" as s_13.
Understand "chair" as s_13.
The s_13 is in r_2.
The description of s_14 is "The [noun] is solid.".
The printed name of s_14 is "desk".
Understand "desk" as s_14.
The s_14 is in r_1.
The description of s_2 is "The [noun] is undependable.".
The printed name of s_2 is "nightstand".
Understand "nightstand" as s_2.
The s_2 is in r_1.
The description of s_3 is "The [noun] is unstable.".
The printed name of s_3 is "counter".
Understand "counter" as s_3.
The s_3 is in r_2.
The description of s_4 is "The [noun] is solid.".
The printed name of s_4 is "dressing table".
Understand "dressing table" as s_4.
Understand "dressing" as s_4.
Understand "table" as s_4.
The s_4 is in r_1.
The description of s_5 is "The [noun] is reliable.".
The printed name of s_5 is "hat rack".
Understand "hat rack" as s_5.
Understand "hat" as s_5.
Understand "rack" as s_5.
The s_5 is in r_0.
The description of s_6 is "The [noun] is wobbly.".
The printed name of s_6 is "stove".
Understand "stove" as s_6.
The s_6 is in r_2.
The description of s_7 is "The [noun] is durable.".
The printed name of s_7 is "coat hanger".
Understand "coat hanger" as s_7.
Understand "coat" as s_7.
Understand "hanger" as s_7.
The s_7 is in r_0.
The description of s_8 is "The [noun] is solid.".
The printed name of s_8 is "umbrella stand".
Understand "umbrella stand" as s_8.
Understand "umbrella" as s_8.
Understand "stand" as s_8.
The s_8 is in r_0.
The description of s_9 is "The [noun] is an unstable piece of garbage.".
The printed name of s_9 is "ladderback chair".
Understand "ladderback chair" as s_9.
Understand "ladderback" as s_9.
Understand "chair" as s_9.
The s_9 is in r_2.
The description of slot_0 is "".
The printed name of slot_0 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_1 is "".
The printed name of slot_1 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_2 is "".
The printed name of slot_2 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_3 is "".
The printed name of slot_3 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_4 is "".
The printed name of slot_4 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_5 is "".
The printed name of slot_5 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_6 is "".
The printed name of slot_6 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_7 is "".
The printed name of slot_7 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of o_0 is "The [noun] is brand new.".
The printed name of o_0 is "clean striped blazer".
Understand "clean striped blazer" as o_0.
Understand "clean" as o_0.
Understand "striped" as o_0.
Understand "blazer" as o_0.
The o_0 is in the c_4.
The description of o_2 is "The [noun] appears well matched to everything else here".
The printed name of o_2 is "running shoes".
The indefinite article of o_2 is "a pair of".
Understand "running shoes" as o_2.
Understand "running" as o_2.
Understand "shoes" as o_2.
The o_2 is on the s_3.
The description of o_3 is "The [noun] is cheap looking.".
The printed name of o_3 is "gray tie".
Understand "gray tie" as o_3.
Understand "gray" as o_3.
Understand "tie" as o_3.
The o_3 is on the s_10.


The player is in r_1.

The quest0 completed is a truth state that varies.
The quest0 completed is usually false.

Test quest0_0 with ""

Every turn:
	if quest0 completed is true:
		do nothing;
	else if The o_0 is in the c_2:
		increase the score by 1; [Quest completed]
		Now the quest0 completed is true;

The quest1 completed is a truth state that varies.
The quest1 completed is usually false.

Test quest1_0 with ""

Every turn:
	if quest1 completed is true:
		do nothing;
	else if The o_1 is in the c_2:
		increase the score by 1; [Quest completed]
		Now the quest1 completed is true;

The quest2 completed is a truth state that varies.
The quest2 completed is usually false.

Test quest2_0 with ""

Every turn:
	if quest2 completed is true:
		do nothing;
	else if The o_2 is in the c_4:
		increase the score by 1; [Quest completed]
		Now the quest2 completed is true;

The quest3 completed is a truth state that varies.
The quest3 completed is usually false.

Test quest3_0 with ""


Test quest3_1 with ""

Every turn:
	if quest3 completed is true:
		do nothing;
	else if The o_3 is in the c_2:
		increase the score by 1; [Quest completed]
		Now the quest3 completed is true;
	else if The o_3 is in the c_6:
		increase the score by 1; [Quest completed]
		Now the quest3 completed is true;

Use scoring. The maximum score is 4.
This is the simpler notify score changes rule:
	If the score is not the last notified score:
		let V be the score - the last notified score;
		say "Your score has just gone up by [V in words] ";
		if V > 1:
			say "points.";
		else:
			say "point.";
		Now the last notified score is the score;
	if score is maximum score:
		end the story finally; [Win]

The simpler notify score changes rule substitutes for the notify score changes rule.

Rule for listing nondescript items:
	stop.

Rule for printing the banner text:
	say "[fixed letter spacing]";
	say "                    ________  ________  __    __  ________        [line break]";
	say "                   |        \|        \|  \  |  \|        \       [line break]";
	say "                    \$$$$$$$$| $$$$$$$$| $$  | $$ \$$$$$$$$       [line break]";
	say "                      | $$   | $$__     \$$\/  $$   | $$          [line break]";
	say "                      | $$   | $$  \     >$$  $$    | $$          [line break]";
	say "                      | $$   | $$$$$    /  $$$$\    | $$          [line break]";
	say "                      | $$   | $$_____ |  $$ \$$\   | $$          [line break]";
	say "                      | $$   | $$     \| $$  | $$   | $$          [line break]";
	say "                       \$$    \$$$$$$$$ \$$   \$$    \$$          [line break]";
	say "              __       __   ______   _______   __        _______  [line break]";
	say "             |  \  _  |  \ /      \ |       \ |  \      |       \ [line break]";
	say "             | $$ / \ | $$|  $$$$$$\| $$$$$$$\| $$      | $$$$$$$\[line break]";
	say "             | $$/  $\| $$| $$  | $$| $$__| $$| $$      | $$  | $$[line break]";
	say "             | $$  $$$\ $$| $$  | $$| $$    $$| $$      | $$  | $$[line break]";
	say "             | $$ $$\$$\$$| $$  | $$| $$$$$$$\| $$      | $$  | $$[line break]";
	say "             | $$$$  \$$$$| $$__/ $$| $$  | $$| $$_____ | $$__/ $$[line break]";
	say "             | $$$    \$$$ \$$    $$| $$  | $$| $$     \| $$    $$[line break]";
	say "              \$$      \$$  \$$$$$$  \$$   \$$ \$$$$$$$$ \$$$$$$$ [line break]";
	say "[variable letter spacing][line break]";
	say "[objective][line break]".

Include Basic Screen Effects by Emily Short.

Rule for printing the player's obituary:
	if story has ended finally:
		center "*** The End ***";
	else:
		center "*** You lost! ***";
	say paragraph break;
	say "You scored [score] out of a possible [maximum score], in [turn count] turn(s).";
	[wait for any key;
	stop game abruptly;]
	rule succeeds.

Rule for implicitly taking something (called target):
	if target is fixed in place:
		say "The [target] is fixed in place.";
	otherwise:
		say "You need to take the [target] first.";
		set pronouns from target;
	stop.

Does the player mean doing something:
	if the noun is not nothing and the second noun is nothing and the player's command matches the text printed name of the noun:
		it is likely;
	if the noun is nothing and the second noun is not nothing and the player's command matches the text printed name of the second noun:
		it is likely;
	if the noun is not nothing and the second noun is not nothing and the player's command matches the text printed name of the noun and the player's command matches the text printed name of the second noun:
		it is very likely.  [Handle action with two arguments.]

Printing the content of the room is an activity.
Rule for printing the content of the room:
	let R be the location of the player;
	say "Room contents:[line break]";
	list the contents of R, with newlines, indented, including all contents, with extra indentation.

Printing the content of the world is an activity.
Rule for printing the content of the world:
	let L be the list of the rooms;
	say "World: [line break]";
	repeat with R running through L:
		say "  [the internal name of R][line break]";
	repeat with R running through L:
		say "[the internal name of R]:[line break]";
		if the list of things in R is empty:
			say "  nothing[line break]";
		otherwise:
			list the contents of R, with newlines, indented, including all contents, with extra indentation.

Printing the content of the inventory is an activity.
Rule for printing the content of the inventory:
	say "Inventory:[line break]";
	list the contents of the player, with newlines, indented, giving inventory information, including all contents, with extra indentation.

Printing the content of nowhere is an activity.
Rule for printing the content of nowhere:
	say "Nowhere:[line break]";
	let L be the list of the off-stage things;
	repeat with thing running through L:
		say "  [thing][line break]";

Printing the things on the floor is an activity.
Rule for printing the things on the floor:
	let R be the location of the player;
	let L be the list of things in R;
	remove yourself from L;
	remove the list of containers from L;
	remove the list of supporters from L;
	remove the list of doors from L;
	if the number of entries in L is greater than 0:
		say "There is [L with indefinite articles] on the floor.";

After printing the name of something (called target) while
printing the content of the room
or printing the content of the world
or printing the content of the inventory
or printing the content of nowhere:
	follow the property-aggregation rules for the target.

The property-aggregation rules are an object-based rulebook.
The property-aggregation rulebook has a list of text called the tagline.

[At the moment, we only support "open/unlocked", "closed/unlocked" and "closed/locked" for doors and containers.]
[A first property-aggregation rule for an openable open thing (this is the mention open openables rule):
	add "open" to the tagline.

A property-aggregation rule for an openable closed thing (this is the mention closed openables rule):
	add "closed" to the tagline.

A property-aggregation rule for an lockable unlocked thing (this is the mention unlocked lockable rule):
	add "unlocked" to the tagline.

A property-aggregation rule for an lockable locked thing (this is the mention locked lockable rule):
	add "locked" to the tagline.]

A first property-aggregation rule for an openable lockable open unlocked thing (this is the mention open openables rule):
	add "open" to the tagline.

A property-aggregation rule for an openable lockable closed unlocked thing (this is the mention closed openables rule):
	add "closed" to the tagline.

A property-aggregation rule for an openable lockable closed locked thing (this is the mention locked openables rule):
	add "locked" to the tagline.

A property-aggregation rule for a lockable thing (called the lockable thing) (this is the mention matching key of lockable rule):
	let X be the matching key of the lockable thing;
	if X is not nothing:
		add "match [X]" to the tagline.

A property-aggregation rule for an edible off-stage thing (this is the mention eaten edible rule):
	add "eaten" to the tagline.

The last property-aggregation rule (this is the print aggregated properties rule):
	if the number of entries in the tagline is greater than 0:
		say " ([tagline])";
		rule succeeds;
	rule fails;

The objective part 0 is some text that varies. The objective part 0 is "Welcome to TextWorld! You find yourself in a messy house. Many things are not in their usual location. Let's clean up this place. After you'll have done, this little house is going to be spick and spa".
The objective part 1 is some text that varies. The objective part 1 is "n! Look for anything that is out of place and put it away in its proper location.".

An objective is some text that varies. The objective is "[objective part 0][objective part 1]".
Printing the objective is an action applying to nothing.
Carry out printing the objective:
	say "[objective]".

Understand "goal" as printing the objective.

The taking action has an object called previous locale (matched as "from").

Setting action variables for taking:
	now previous locale is the holder of the noun.

Report taking something from the location:
	say "You pick up [the noun] from the ground." instead.

Report taking something:
	say "You take [the noun] from [the previous locale]." instead.

Report dropping something:
	say "You drop [the noun] on the ground." instead.

The print state option is a truth state that varies.
The print state option is usually false.

Turning on the print state option is an action applying to nothing.
Carry out turning on the print state option:
	Now the print state option is true.

Turning off the print state option is an action applying to nothing.
Carry out turning off the print state option:
	Now the print state option is false.

Printing the state is an activity.
Rule for printing the state:
	let R be the location of the player;
	say "Room: [line break] [the internal name of R][line break]";
	[say "[line break]";
	carry out the printing the content of the room activity;]
	say "[line break]";
	carry out the printing the content of the world activity;
	say "[line break]";
	carry out the printing the content of the inventory activity;
	say "[line break]";
	carry out the printing the content of nowhere activity;
	say "[line break]".

Printing the entire state is an action applying to nothing.
Carry out printing the entire state:
	say "-=STATE START=-[line break]";
	carry out the printing the state activity;
	say "[line break]Score:[line break] [score]/[maximum score][line break]";
	say "[line break]Objective:[line break] [objective][line break]";
	say "[line break]Inventory description:[line break]";
	say "  You are carrying: [a list of things carried by the player].[line break]";
	say "[line break]Room description:[line break]";
	try looking;
	say "[line break]-=STATE STOP=-";

Every turn:
	if extra description command option is true:
		say "<description>";
		try looking;
		say "</description>";
	if extra inventory command option is true:
		say "<inventory>";
		try taking inventory;
		say "</inventory>";
	if extra score command option is true:
		say "<score>[line break][score][line break]</score>";
	if extra score command option is true:
		say "<moves>[line break][turn count][line break]</moves>";
	if print state option is true:
		try printing the entire state;

When play ends:
	if print state option is true:
		try printing the entire state;

After looking:
	carry out the printing the things on the floor activity.

Understand "print_state" as printing the entire state.
Understand "enable print state option" as turning on the print state option.
Understand "disable print state option" as turning off the print state option.

Before going through a closed door (called the blocking door):
	say "You have to open the [blocking door] first.";
	stop.

Before opening a locked door (called the locked door):
	let X be the matching key of the locked door;
	if X is nothing:
		say "The [locked door] is welded shut.";
	otherwise:
		say "You have to unlock the [locked door] with the [X] first.";
	stop.

Before opening a locked container (called the locked container):
	let X be the matching key of the locked container;
	if X is nothing:
		say "The [locked container] is welded shut.";
	otherwise:
		say "You have to unlock the [locked container] with the [X] first.";
	stop.

Displaying help message is an action applying to nothing.
Carry out displaying help message:
	say "[fixed letter spacing]Available commands:[line break]";
	say "  look:                describe the current room[line break]";
	say "  goal:                print the goal of this game[line break]";
	say "  inventory:           print player's inventory[line break]";
	say "  go <dir>:            move the player north, east, south or west[line break]";
	say "  examine ...:         examine something more closely[line break]";
	say "  eat ...:             eat edible food[line break]";
	say "  open ...:            open a door or a container[line break]";
	say "  close ...:           close a door or a container[line break]";
	say "  drop ...:            drop an object on the floor[line break]";
	say "  take ...:            take an object that is on the floor[line break]";
	say "  put ... on ...:      place an object on a supporter[line break]";
	say "  take ... from ...:   take an object from a container or a supporter[line break]";
	say "  insert ... into ...: place an object into a container[line break]";
	say "  lock ... with ...:   lock a door or a container with a key[line break]";
	say "  unlock ... with ...: unlock a door or a container with a key[line break]";

Understand "help" as displaying help message.

Taking all is an action applying to nothing.
Check taking all:
	say "You have to be more specific!";
	rule fails.

Understand "take all" as taking all.
Understand "get all" as taking all.
Understand "pick up all" as taking all.

Understand "take each" as taking all.
Understand "get each" as taking all.
Understand "pick up each" as taking all.

Understand "take everything" as taking all.
Understand "get everything" as taking all.
Understand "pick up everything" as taking all.

The extra description command option is a truth state that varies.
The extra description command option is usually false.

Turning on the extra description command option is an action applying to nothing.
Carry out turning on the extra description command option:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	Now the extra description command option is true.

Understand "tw-extra-infos description" as turning on the extra description command option.

The extra inventory command option is a truth state that varies.
The extra inventory command option is usually false.

Turning on the extra inventory command option is an action applying to nothing.
Carry out turning on the extra inventory command option:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	Now the extra inventory command option is true.

Understand "tw-extra-infos inventory" as turning on the extra inventory command option.

The extra score command option is a truth state that varies.
The extra score command option is usually false.

Turning on the extra score command option is an action applying to nothing.
Carry out turning on the extra score command option:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	Now the extra score command option is true.

Understand "tw-extra-infos score" as turning on the extra score command option.

The extra moves command option is a truth state that varies.
The extra moves command option is usually false.

Turning on the extra moves command option is an action applying to nothing.
Carry out turning on the extra moves command option:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	Now the extra moves command option is true.

Understand "tw-extra-infos moves" as turning on the extra moves command option.

To trace the actions:
	(- trace_actions = 1; -).

Tracing the actions is an action applying to nothing.
Carry out tracing the actions:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	trace the actions;

Understand "tw-trace-actions" as tracing the actions.

The restrict commands option is a truth state that varies.
The restrict commands option is usually false.

Turning on the restrict commands option is an action applying to nothing.
Carry out turning on the restrict commands option:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	Now the restrict commands option is true.

Understand "restrict commands" as turning on the restrict commands option.

The taking allowed flag is a truth state that varies.
The taking allowed flag is usually false.

Before removing something from something:
	now the taking allowed flag is true.

After removing something from something:
	now the taking allowed flag is false.

Before taking a thing (called the object) when the object is on a supporter (called the supporter):
	if the restrict commands option is true and taking allowed flag is false:
		say "Can't see any [object] on the floor! Try taking the [object] from the [supporter] instead.";
		rule fails.

Before of taking a thing (called the object) when the object is in a container (called the container):
	if the restrict commands option is true and taking allowed flag is false:
		say "Can't see any [object] on the floor! Try taking the [object] from the [container] instead.";
		rule fails.

Understand "take [something]" as removing it from.

Rule for supplying a missing second noun while removing:
	if restrict commands option is false and noun is on a supporter (called the supporter):
		now the second noun is the supporter;
	else if restrict commands option is false and noun is in a container (called the container):
		now the second noun is the container;
	else:
		try taking the noun;
		say ""; [Needed to avoid printing a default message.]

The version number is always 1.

Reporting the version number is an action applying to nothing.
Carry out reporting the version number:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	say "[version number]".

Understand "tw-print version" as reporting the version number.

Reporting max score is an action applying to nothing.
Carry out reporting max score:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	say "[maximum score]".

Understand "tw-print max_score" as reporting max score.

To print id of (something - thing):
	(- print {something}, "^"; -).

Printing the id of player is an action applying to nothing.
Carry out printing the id of player:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	print id of player.

Printing the id of EndOfObject is an action applying to nothing.
Carry out printing the id of EndOfObject:
	Decrease turn count by 1;  [Internal framework commands shouldn't count as a turn.]
	print id of EndOfObject.

Understand "tw-print player id" as printing the id of player.
Understand "tw-print EndOfObject id" as printing the id of EndOfObject.

There is a EndOfObject.

