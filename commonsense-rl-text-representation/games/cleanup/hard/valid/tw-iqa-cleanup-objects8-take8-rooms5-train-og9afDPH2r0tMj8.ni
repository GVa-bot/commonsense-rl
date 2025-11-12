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


The r_0 and the r_1 and the r_4 and the r_3 and the r_2 are rooms.

The internal name of r_0 is "corridor".
The printed name of r_0 is "-= Corridor =-".
The corridor part 0 is some text that varies. The corridor part 0 is "You arrive in a corridor. An usual kind of place.

 You make out [if c_4 is locked]a locked[else if c_4 is open]an opened[otherwise]a closed[end if]".
The corridor part 1 is some text that varies. The corridor part 1 is " shoe cabinet.[if c_4 is open and there is something in the c_4] The shoe cabinet contains [a list of things in the c_4].[end if]".
The corridor part 2 is some text that varies. The corridor part 2 is "[if c_4 is open and the c_4 contains nothing] The shoe cabinet is empty! This is the worst thing that could possibly happen, ever![end if]".
The corridor part 3 is some text that varies. The corridor part 3 is " You see an umbrella stand. [if there is something on the s_3]You see [a list of things on the s_3] on the umbrella stand.[end if]".
The corridor part 4 is some text that varies. The corridor part 4 is "[if there is nothing on the s_3]Unfortunately, there isn't a thing on it.[end if]".
The corridor part 5 is some text that varies. The corridor part 5 is " You hear a noise behind you and spin around, but you can't see anything other than a hat rack. [if there is something on the s_4]You see [a list of things on the s_4] on the hat rack.[end if]".
The corridor part 6 is some text that varies. The corridor part 6 is "[if there is nothing on the s_4]Looks like someone's already been here and taken everything off it, though.[end if]".
The corridor part 7 is some text that varies. The corridor part 7 is " You bend down to tie your shoe. When you stand up, you notice a key holder. The key holder is normal.[if there is something on the s_5] On the key holder you can make out [a list of things on the s_5].[end if]".
The corridor part 8 is some text that varies. The corridor part 8 is "[if there is nothing on the s_5] But oh no! there's nothing on this piece of trash. Oh! Why couldn't there just be stuff on it?[end if]".
The corridor part 9 is some text that varies. The corridor part 9 is " You can make out a coat hanger. You wonder idly who left that here. The coat hanger is standard.[if there is something on the s_6] On the coat hanger you see [a list of things on the s_6].[end if]".
The corridor part 10 is some text that varies. The corridor part 10 is "[if there is nothing on the s_6] But oh no! there's nothing on this piece of garbage. You make a mental note to not get your hopes up the next time you see a coat hanger in a room.[end if]".
The corridor part 11 is some text that varies. The corridor part 11 is "

There is an exit to the north. Don't worry, there is no door. There is an exit to the west.".
The description of r_0 is "[corridor part 0][corridor part 1][corridor part 2][corridor part 3][corridor part 4][corridor part 5][corridor part 6][corridor part 7][corridor part 8][corridor part 9][corridor part 10][corridor part 11]".

The r_1 is mapped west of r_0.
The r_3 is mapped north of r_0.
The internal name of r_1 is "bathroom".
The printed name of r_1 is "-= Bathroom =-".
The bathroom part 0 is some text that varies. The bathroom part 0 is "You've entered a bathroom.

 You can see a shower.[if c_2 is open and there is something in the c_2] The shower contains [a list of things in the c_2].[end if]".
The bathroom part 1 is some text that varies. The bathroom part 1 is "[if c_2 is open and the c_2 contains nothing] The shower is empty! This is the worst thing that could possibly happen, ever![end if]".
The bathroom part 2 is some text that varies. The bathroom part 2 is " You can see a bathroom cabinet, so there's that.[if c_5 is open and there is something in the c_5] The bathroom cabinet contains [a list of things in the c_5].[end if]".
The bathroom part 3 is some text that varies. The bathroom part 3 is "[if c_5 is open and the c_5 contains nothing] The bathroom cabinet is empty! This is the worst thing that could possibly happen, ever![end if]".
The bathroom part 4 is some text that varies. The bathroom part 4 is " As if things weren't amazing enough already, you can even see a pedal bin.[if c_6 is open and there is something in the c_6] The pedal bin contains [a list of things in the c_6].[end if]".
The bathroom part 5 is some text that varies. The bathroom part 5 is "[if c_6 is open and the c_6 contains nothing] What a letdown! The pedal bin is empty![end if]".
The bathroom part 6 is some text that varies. The bathroom part 6 is " Were you looking for a toilet? Because look over there, it's a toilet. The toilet is white.[if there is something on the s_1] On the toilet you see [a list of things on the s_1]. Wow! Just like in the movies![end if]".
The bathroom part 7 is some text that varies. The bathroom part 7 is "[if there is nothing on the s_1] But the thing is empty, unfortunately. Oh! Why couldn't there just be stuff on it?[end if]".
The bathroom part 8 is some text that varies. The bathroom part 8 is " If you haven't noticed it already, there seems to be something there by the wall, it's a wall hook. The wall hook is normal.[if there is something on the s_10] On the wall hook you see [a list of things on the s_10].[end if]".
The bathroom part 9 is some text that varies. The bathroom part 9 is "[if there is nothing on the s_10] But the thing hasn't got anything on it. It would have been so cool if there was stuff on the wall hook.[end if]".
The bathroom part 10 is some text that varies. The bathroom part 10 is " What's that over there? It looks like it's a towel rail. The towel rail is usual.[if there is something on the s_11] On the towel rail you can see [a list of things on the s_11].[end if]".
The bathroom part 11 is some text that varies. The bathroom part 11 is "[if there is nothing on the s_11] But oh no! there's nothing on this piece of garbage. Hm. Oh well[end if]".
The bathroom part 12 is some text that varies. The bathroom part 12 is " You see a gleam over in a corner, where you can see a sink. The sink is typical.[if there is something on the s_2] On the sink you make out [a list of things on the s_2].[end if]".
The bathroom part 13 is some text that varies. The bathroom part 13 is "[if there is nothing on the s_2] However, the sink, like an empty sink, has nothing on it.[end if]".
The bathroom part 14 is some text that varies. The bathroom part 14 is " As if things weren't amazing enough already, you can even see a bath mat. The bath mat is typical.[if there is something on the s_21] On the bath mat you make out [a list of things on the s_21].[end if]".
The bathroom part 15 is some text that varies. The bathroom part 15 is "[if there is nothing on the s_21] But oh no! there's nothing on this piece of garbage.[end if]".
The bathroom part 16 is some text that varies. The bathroom part 16 is " You see a dressing table. The dressing table is standard.[if there is something on the s_7] On the dressing table you see [a list of things on the s_7].[end if]".
The bathroom part 17 is some text that varies. The bathroom part 17 is "[if there is nothing on the s_7] Unfortunately, there isn't a thing on it.[end if]".
The bathroom part 18 is some text that varies. The bathroom part 18 is " Look over there! a bathtub. [if there is something on the s_8]On the bathtub you make out [a list of things on the s_8]. Wow! Just like in the movies![end if]".
The bathroom part 19 is some text that varies. The bathroom part 19 is "[if there is nothing on the s_8]Looks like someone's already been here and taken everything off it, though.[end if]".
The bathroom part 20 is some text that varies. The bathroom part 20 is " Were you looking for a toilet roll holder? Because look over there, it's a toilet roll holder. The toilet roll holder is standard.[if there is something on the s_9] On the toilet roll holder you see [a list of things on the s_9].[end if]".
The bathroom part 21 is some text that varies. The bathroom part 21 is "[if there is nothing on the s_9] But the thing is empty.[end if]".
The bathroom part 22 is some text that varies. The bathroom part 22 is "

There is an exit to the east. Don't worry, there is no door. You don't like doors? Why not try going north, that entranceway is not blocked by one.".
The description of r_1 is "[bathroom part 0][bathroom part 1][bathroom part 2][bathroom part 3][bathroom part 4][bathroom part 5][bathroom part 6][bathroom part 7][bathroom part 8][bathroom part 9][bathroom part 10][bathroom part 11][bathroom part 12][bathroom part 13][bathroom part 14][bathroom part 15][bathroom part 16][bathroom part 17][bathroom part 18][bathroom part 19][bathroom part 20][bathroom part 21][bathroom part 22]".

The r_2 is mapped north of r_1.
The r_0 is mapped east of r_1.
The internal name of r_4 is "pantry".
The printed name of r_4 is "-= Pantry =-".
The pantry part 0 is some text that varies. The pantry part 0 is "You are in a pantry. A standard kind of place.

 You lean against the wall, inadvertently pressing a secret button. The wall opens up to reveal a shelf. The shelf is wooden.[if there is something on the s_18] On the shelf you can see [a list of things on the s_18].[end if]".
The pantry part 1 is some text that varies. The pantry part 1 is "[if there is nothing on the s_18] But the thing is empty, unfortunately. Sometimes, just sometimes, TextWorld can just be the worst.[end if]".
The pantry part 2 is some text that varies. The pantry part 2 is " You can see a folding chair. The folding chair is wooden.[if there is something on the s_19] On the folding chair you make out [a list of things on the s_19].[end if]".
The pantry part 3 is some text that varies. The pantry part 3 is "[if there is nothing on the s_19] But the thing is empty. You think about smashing the folding chair to bits, throwing the bits into a pit, etc, until you get bored and decide to move on.[end if]".
The pantry part 4 is some text that varies. The pantry part 4 is "

 There is [if d_0 is open]an open[otherwise]a closed[end if]".
The pantry part 5 is some text that varies. The pantry part 5 is " frosted-glass door leading west.".
The description of r_4 is "[pantry part 0][pantry part 1][pantry part 2][pantry part 3][pantry part 4][pantry part 5]".

west of r_4 and east of r_3 is a door called d_0.
The internal name of r_3 is "kitchen".
The printed name of r_3 is "-= Kitchen =-".
The kitchen part 0 is some text that varies. The kitchen part 0 is "You're now in the kitchen.

 You make out [if c_0 is locked]a locked[else if c_0 is open]an opened[otherwise]a closed[end if]".
The kitchen part 1 is some text that varies. The kitchen part 1 is " fridge in the room.[if c_0 is open and there is something in the c_0] The fridge contains [a list of things in the c_0].[end if]".
The kitchen part 2 is some text that varies. The kitchen part 2 is "[if c_0 is open and the c_0 contains nothing] What a letdown! The fridge is empty![end if]".
The kitchen part 3 is some text that varies. The kitchen part 3 is " You smell a hideous smell, and follow it to a kitchen cupboard. Wow, isn't TextWorld just the best?[if c_1 is open and there is something in the c_1] The kitchen cupboard contains [a list of things in the c_1]. Make a note of this, you might have to put stuff on or in it later on.[end if]".
The kitchen part 4 is some text that varies. The kitchen part 4 is "[if c_1 is open and the c_1 contains nothing] The kitchen cupboard is empty! What a waste of a day![end if]".
The kitchen part 5 is some text that varies. The kitchen part 5 is " You see [if c_10 is locked]a locked[else if c_10 is open]an opened[otherwise]a closed[end if]".
The kitchen part 6 is some text that varies. The kitchen part 6 is " cutlery drawer.[if c_10 is open and there is something in the c_10] The cutlery drawer contains [a list of things in the c_10]. I mean, just wow! Isn't TextWorld just the best?[end if]".
The kitchen part 7 is some text that varies. The kitchen part 7 is "[if c_10 is open and the c_10 contains nothing] The cutlery drawer is empty, what a horrible day![end if]".
The kitchen part 8 is some text that varies. The kitchen part 8 is " You can see a dishwasher.[if c_11 is open and there is something in the c_11] The dishwasher contains [a list of things in the c_11].[end if]".
The kitchen part 9 is some text that varies. The kitchen part 9 is "[if c_11 is open and the c_11 contains nothing] What a letdown! The dishwasher is empty![end if]".
The kitchen part 10 is some text that varies. The kitchen part 10 is " You see [if c_12 is locked]a locked[else if c_12 is open]an opened[otherwise]a closed[end if]".
The kitchen part 11 is some text that varies. The kitchen part 11 is " trash can in the corner.[if c_12 is open and there is something in the c_12] The trash can contains [a list of things in the c_12].[end if]".
The kitchen part 12 is some text that varies. The kitchen part 12 is "[if c_12 is open and the c_12 contains nothing] The trash can is empty, what a horrible day![end if]".
The kitchen part 13 is some text that varies. The kitchen part 13 is " [if c_9 is locked]A locked[else if c_9 is open]An open[otherwise]A closed[end if]".
The kitchen part 14 is some text that varies. The kitchen part 14 is " oven is close by.[if c_9 is open and there is something in the c_9] The oven contains [a list of things in the c_9].[end if]".
The kitchen part 15 is some text that varies. The kitchen part 15 is "[if c_9 is open and the c_9 contains nothing] The oven is empty! What a waste of a day![end if]".
The kitchen part 16 is some text that varies. The kitchen part 16 is " You see a dining table. The dining table is massive.[if there is something on the s_0] On the dining table you see [a list of things on the s_0].[end if]".
The kitchen part 17 is some text that varies. The kitchen part 17 is "[if there is nothing on the s_0] The dining table appears to be empty.[end if]".
The kitchen part 18 is some text that varies. The kitchen part 18 is " You hear a noise behind you and spin around, but you can't see anything other than a ladderback chair! The ladderback chair is solid.[if there is something on the s_15] On the ladderback chair you can see [a list of things on the s_15].[end if]".
The kitchen part 19 is some text that varies. The kitchen part 19 is "[if there is nothing on the s_15] But the thing hasn't got anything on it. Sometimes, just sometimes, TextWorld can just be the worst.[end if]".
The kitchen part 20 is some text that varies. The kitchen part 20 is " You can make out a dining chair. [if there is something on the s_16]On the dining chair you can make out [a list of things on the s_16]. Suddenly, you bump your head on the ceiling, but it's not such a bad bump that it's going to prevent you from looking at objects and even things.[end if]".
The kitchen part 21 is some text that varies. The kitchen part 21 is "[if there is nothing on the s_16]However, the dining chair, like an empty dining chair, has nothing on it. You make a mental note to not get your hopes up the next time you see a dining chair in a room.[end if]".
The kitchen part 22 is some text that varies. The kitchen part 22 is " You see a counter. The counter is vast.[if there is something on the s_17] On the counter you see [a list of things on the s_17].[end if]".
The kitchen part 23 is some text that varies. The kitchen part 23 is "[if there is nothing on the s_17] But oh no! there's nothing on this piece of trash.[end if]".
The kitchen part 24 is some text that varies. The kitchen part 24 is " You see a stove. The stove is conventional.[if there is something on the s_20] On the stove you see [a list of things on the s_20].[end if]".
The kitchen part 25 is some text that varies. The kitchen part 25 is "[if there is nothing on the s_20] But the thing hasn't got anything on it.[end if]".
The kitchen part 26 is some text that varies. The kitchen part 26 is "

 There is [if d_0 is open]an open[otherwise]a closed[end if]".
The kitchen part 27 is some text that varies. The kitchen part 27 is " frosted-glass door leading east. You don't like doors? Why not try going south, that entranceway is not blocked by one.".
The description of r_3 is "[kitchen part 0][kitchen part 1][kitchen part 2][kitchen part 3][kitchen part 4][kitchen part 5][kitchen part 6][kitchen part 7][kitchen part 8][kitchen part 9][kitchen part 10][kitchen part 11][kitchen part 12][kitchen part 13][kitchen part 14][kitchen part 15][kitchen part 16][kitchen part 17][kitchen part 18][kitchen part 19][kitchen part 20][kitchen part 21][kitchen part 22][kitchen part 23][kitchen part 24][kitchen part 25][kitchen part 26][kitchen part 27]".

The r_0 is mapped south of r_3.
east of r_3 and west of r_4 is a door called d_0.
The internal name of r_2 is "laundry room".
The printed name of r_2 is "-= Laundry Room =-".
The laundry room part 0 is some text that varies. The laundry room part 0 is "You find yourself in a laundry room. A standard kind of place.

 You make out [if c_3 is locked]a locked[else if c_3 is open]an opened[otherwise]a closed[end if]".
The laundry room part 1 is some text that varies. The laundry room part 1 is " washing machine.[if c_3 is open and there is something in the c_3] The washing machine contains [a list of things in the c_3].[end if]".
The laundry room part 2 is some text that varies. The laundry room part 2 is "[if c_3 is open and the c_3 contains nothing] The washing machine is empty! This is the worst thing that could possibly happen, ever![end if]".
The laundry room part 3 is some text that varies. The laundry room part 3 is " You can see a clothes drier.[if c_7 is open and there is something in the c_7] The clothes drier contains [a list of things in the c_7]. You wonder idly who left that here.[end if]".
The laundry room part 4 is some text that varies. The laundry room part 4 is "[if c_7 is open and the c_7 contains nothing] The clothes drier is empty! What a waste of a day![end if]".
The laundry room part 5 is some text that varies. The laundry room part 5 is " You make out [if c_8 is locked]a locked[else if c_8 is open]an opened[otherwise]a closed[end if]".
The laundry room part 6 is some text that varies. The laundry room part 6 is " laundry basket.[if c_8 is open and there is something in the c_8] The laundry basket contains [a list of things in the c_8].[end if]".
The laundry room part 7 is some text that varies. The laundry room part 7 is "[if c_8 is open and the c_8 contains nothing] The laundry basket is empty! What a waste of a day![end if]".
The laundry room part 8 is some text that varies. The laundry room part 8 is " You scan the room, seeing a bench. [if there is something on the s_12]On the bench you see [a list of things on the s_12].[end if]".
The laundry room part 9 is some text that varies. The laundry room part 9 is "[if there is nothing on the s_12]But the thing is empty.[end if]".
The laundry room part 10 is some text that varies. The laundry room part 10 is " You can see a suspended shelf. [if there is something on the s_13]You see [a list of things on the s_13] on the suspended shelf. Classic TextWorld.[end if]".
The laundry room part 11 is some text that varies. The laundry room part 11 is "[if there is nothing on the s_13]But the thing is empty, unfortunately.[end if]".
The laundry room part 12 is some text that varies. The laundry room part 12 is " You make out a work table. The work table is typical.[if there is something on the s_14] On the work table you can see [a list of things on the s_14].[end if]".
The laundry room part 13 is some text that varies. The laundry room part 13 is "[if there is nothing on the s_14] Looks like someone's already been here and taken everything off it, though.[end if]".
The laundry room part 14 is some text that varies. The laundry room part 14 is "

There is an exit to the south. Don't worry, there is no door.".
The description of r_2 is "[laundry room part 0][laundry room part 1][laundry room part 2][laundry room part 3][laundry room part 4][laundry room part 5][laundry room part 6][laundry room part 7][laundry room part 8][laundry room part 9][laundry room part 10][laundry room part 11][laundry room part 12][laundry room part 13][laundry room part 14]".

The r_1 is mapped south of r_2.

The c_0 and the c_1 and the c_10 and the c_11 and the c_12 and the c_2 and the c_3 and the c_4 and the c_5 and the c_6 and the c_7 and the c_8 and the c_9 are containers.
The c_0 and the c_1 and the c_10 and the c_11 and the c_12 and the c_2 and the c_3 and the c_4 and the c_5 and the c_6 and the c_7 and the c_8 and the c_9 are privately-named.
The d_0 are doors.
The d_0 are privately-named.
The o_2 and the o_5 and the o_0 and the o_1 and the o_3 and the o_4 and the o_6 and the o_7 are object-likes.
The o_2 and the o_5 and the o_0 and the o_1 and the o_3 and the o_4 and the o_6 and the o_7 are privately-named.
The r_0 and the r_1 and the r_4 and the r_3 and the r_2 are rooms.
The r_0 and the r_1 and the r_4 and the r_3 and the r_2 are privately-named.
The s_0 and the s_1 and the s_10 and the s_11 and the s_12 and the s_13 and the s_14 and the s_15 and the s_16 and the s_17 and the s_18 and the s_19 and the s_2 and the s_20 and the s_21 and the s_3 and the s_4 and the s_5 and the s_6 and the s_7 and the s_8 and the s_9 are supporters.
The s_0 and the s_1 and the s_10 and the s_11 and the s_12 and the s_13 and the s_14 and the s_15 and the s_16 and the s_17 and the s_18 and the s_19 and the s_2 and the s_20 and the s_21 and the s_3 and the s_4 and the s_5 and the s_6 and the s_7 and the s_8 and the s_9 are privately-named.
The slot_0 and the slot_1 and the slot_10 and the slot_11 and the slot_12 and the slot_13 and the slot_14 and the slot_15 and the slot_2 and the slot_3 and the slot_4 and the slot_5 and the slot_6 and the slot_7 and the slot_8 and the slot_9 are things.
The slot_0 and the slot_1 and the slot_10 and the slot_11 and the slot_12 and the slot_13 and the slot_14 and the slot_15 and the slot_2 and the slot_3 and the slot_4 and the slot_5 and the slot_6 and the slot_7 and the slot_8 and the slot_9 are privately-named.

The description of d_0 is "It is what it is, a [noun]. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of d_0 is "frosted-glass door".
Understand "frosted-glass door" as d_0.
Understand "frosted-glass" as d_0.
Understand "door" as d_0.
The d_0 is open.
The description of c_0 is "The [noun] looks robust. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_0 is "fridge".
Understand "fridge" as c_0.
The c_0 is in r_3.
The c_0 is open.
The description of c_1 is "The [noun] looks rugged. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_1 is "kitchen cupboard".
Understand "kitchen cupboard" as c_1.
Understand "kitchen" as c_1.
Understand "cupboard" as c_1.
The c_1 is in r_3.
The c_1 is open.
The description of c_10 is "The [noun] looks ominous. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_10 is "cutlery drawer".
Understand "cutlery drawer" as c_10.
Understand "cutlery" as c_10.
Understand "drawer" as c_10.
The c_10 is in r_3.
The c_10 is open.
The description of c_11 is "The [noun] looks sturdy. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_11 is "dishwasher".
Understand "dishwasher" as c_11.
The c_11 is in r_3.
The c_11 is open.
The description of c_12 is "The [noun] looks robust. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_12 is "trash can".
Understand "trash can" as c_12.
Understand "trash" as c_12.
Understand "can" as c_12.
The c_12 is in r_3.
The c_12 is open.
The description of c_2 is "The [noun] looks solid. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_2 is "shower".
Understand "shower" as c_2.
The c_2 is in r_1.
The c_2 is open.
The description of c_3 is "The [noun] looks towering. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_3 is "washing machine".
Understand "washing machine" as c_3.
Understand "washing" as c_3.
Understand "machine" as c_3.
The c_3 is in r_2.
The c_3 is open.
The description of c_4 is "The [noun] looks rugged. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_4 is "shoe cabinet".
Understand "shoe cabinet" as c_4.
Understand "shoe" as c_4.
Understand "cabinet" as c_4.
The c_4 is in r_0.
The c_4 is open.
The description of c_5 is "The [noun] looks hefty. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to break open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_5 is "bathroom cabinet".
Understand "bathroom cabinet" as c_5.
Understand "bathroom" as c_5.
Understand "cabinet" as c_5.
The c_5 is in r_1.
The c_5 is open.
The description of c_6 is "The [noun] looks grand. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_6 is "pedal bin".
Understand "pedal bin" as c_6.
Understand "pedal" as c_6.
Understand "bin" as c_6.
The c_6 is in r_1.
The c_6 is open.
The description of c_7 is "The [noun] looks durable. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_7 is "clothes drier".
Understand "clothes drier" as c_7.
Understand "clothes" as c_7.
Understand "drier" as c_7.
The c_7 is in r_2.
The c_7 is open.
The description of c_8 is "The [noun] looks stuffy. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to bash open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_8 is "laundry basket".
Understand "laundry basket" as c_8.
Understand "laundry" as c_8.
Understand "basket" as c_8.
The c_8 is in r_2.
The c_8 is open.
The description of c_9 is "The [noun] looks well-built. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_9 is "oven".
Understand "oven" as c_9.
The c_9 is in r_3.
The c_9 is open.
The description of s_0 is "The [noun] is undependable.".
The printed name of s_0 is "dining table".
Understand "dining table" as s_0.
Understand "dining" as s_0.
Understand "table" as s_0.
The s_0 is in r_3.
The description of s_1 is "The [noun] is undependable.".
The printed name of s_1 is "toilet".
Understand "toilet" as s_1.
The s_1 is in r_1.
The description of s_10 is "The [noun] is solidly built.".
The printed name of s_10 is "wall hook".
Understand "wall hook" as s_10.
Understand "wall" as s_10.
Understand "hook" as s_10.
The s_10 is in r_1.
The description of s_11 is "The [noun] is balanced.".
The printed name of s_11 is "towel rail".
Understand "towel rail" as s_11.
Understand "towel" as s_11.
Understand "rail" as s_11.
The s_11 is in r_1.
The description of s_12 is "The [noun] is balanced.".
The printed name of s_12 is "bench".
Understand "bench" as s_12.
The s_12 is in r_2.
The description of s_13 is "The [noun] is reliable.".
The printed name of s_13 is "suspended shelf".
Understand "suspended shelf" as s_13.
Understand "suspended" as s_13.
Understand "shelf" as s_13.
The s_13 is in r_2.
The description of s_14 is "The [noun] is balanced.".
The printed name of s_14 is "work table".
Understand "work table" as s_14.
Understand "work" as s_14.
Understand "table" as s_14.
The s_14 is in r_2.
The description of s_15 is "The [noun] is stable.".
The printed name of s_15 is "ladderback chair".
Understand "ladderback chair" as s_15.
Understand "ladderback" as s_15.
Understand "chair" as s_15.
The s_15 is in r_3.
The description of s_16 is "The [noun] is stable.".
The printed name of s_16 is "dining chair".
Understand "dining chair" as s_16.
Understand "dining" as s_16.
Understand "chair" as s_16.
The s_16 is in r_3.
The description of s_17 is "The [noun] is an unstable piece of junk.".
The printed name of s_17 is "counter".
Understand "counter" as s_17.
The s_17 is in r_3.
The description of s_18 is "The [noun] is solid.".
The printed name of s_18 is "shelf".
Understand "shelf" as s_18.
The s_18 is in r_4.
The description of s_19 is "The [noun] is solid.".
The printed name of s_19 is "folding chair".
Understand "folding chair" as s_19.
Understand "folding" as s_19.
Understand "chair" as s_19.
The s_19 is in r_4.
The description of s_2 is "The [noun] is undependable.".
The printed name of s_2 is "sink".
Understand "sink" as s_2.
The s_2 is in r_1.
The description of s_20 is "The [noun] is stable.".
The printed name of s_20 is "stove".
Understand "stove" as s_20.
The s_20 is in r_3.
The description of s_21 is "The [noun] is balanced.".
The printed name of s_21 is "bath mat".
Understand "bath mat" as s_21.
Understand "bath" as s_21.
Understand "mat" as s_21.
The s_21 is in r_1.
The description of s_3 is "The [noun] is undependable.".
The printed name of s_3 is "umbrella stand".
Understand "umbrella stand" as s_3.
Understand "umbrella" as s_3.
Understand "stand" as s_3.
The s_3 is in r_0.
The description of s_4 is "The [noun] is balanced.".
The printed name of s_4 is "hat rack".
Understand "hat rack" as s_4.
Understand "hat" as s_4.
Understand "rack" as s_4.
The s_4 is in r_0.
The description of s_5 is "The [noun] is durable.".
The printed name of s_5 is "key holder".
Understand "key holder" as s_5.
Understand "key" as s_5.
Understand "holder" as s_5.
The s_5 is in r_0.
The description of s_6 is "The [noun] is balanced.".
The printed name of s_6 is "coat hanger".
Understand "coat hanger" as s_6.
Understand "coat" as s_6.
Understand "hanger" as s_6.
The s_6 is in r_0.
The description of s_7 is "The [noun] is solidly built.".
The printed name of s_7 is "dressing table".
Understand "dressing table" as s_7.
Understand "dressing" as s_7.
Understand "table" as s_7.
The s_7 is in r_1.
The description of s_8 is "The [noun] is an unstable piece of junk.".
The printed name of s_8 is "bathtub".
Understand "bathtub" as s_8.
The s_8 is in r_1.
The description of s_9 is "The [noun] is balanced.".
The printed name of s_9 is "toilet roll holder".
Understand "toilet roll holder" as s_9.
Understand "toilet" as s_9.
Understand "roll" as s_9.
Understand "holder" as s_9.
The s_9 is in r_1.
The description of slot_0 is "".
The printed name of slot_0 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_1 is "".
The printed name of slot_1 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_10 is "".
The printed name of slot_10 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_11 is "".
The printed name of slot_11 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_12 is "".
The printed name of slot_12 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_13 is "".
The printed name of slot_13 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_14 is "".
The printed name of slot_14 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_15 is "".
The printed name of slot_15 is "".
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
The description of slot_8 is "".
The printed name of slot_8 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_9 is "".
The printed name of slot_9 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of o_2 is "The [noun] is unremarkable.".
The printed name of o_2 is "used Q-tip".
Understand "used Q-tip" as o_2.
Understand "used" as o_2.
Understand "Q-tip" as o_2.
The o_2 is in the c_1.
The description of o_5 is "The [noun] looks well matched to everything else here".
The printed name of o_5 is "kettle".
Understand "kettle" as o_5.
The o_5 is in the c_5.
The description of o_0 is "The [noun] is antiquated.".
The printed name of o_0 is "beret".
Understand "beret" as o_0.
The o_0 is on the s_0.
The description of o_1 is "The [noun] appears to be out of place here".
The printed name of o_1 is "shampoo".
The indefinite article of o_1 is "some".
Understand "shampoo" as o_1.
The o_1 is on the s_1.
The description of o_3 is "The [noun] looks well matched to everything else here".
The printed name of o_3 is "clean cleaver".
Understand "clean cleaver" as o_3.
Understand "clean" as o_3.
Understand "cleaver" as o_3.
The o_3 is on the s_16.
The description of o_4 is "The [noun] is antiquated.".
The printed name of o_4 is "wet gray bra".
Understand "wet gray bra" as o_4.
Understand "wet" as o_4.
Understand "gray" as o_4.
Understand "bra" as o_4.
The o_4 is on the s_13.
The description of o_6 is "The [noun] appears to be to fit in here".
The printed name of o_6 is "dirty spoon".
Understand "dirty spoon" as o_6.
Understand "dirty" as o_6.
Understand "spoon" as o_6.
The o_6 is on the s_7.
The description of o_7 is "The [noun] appears to be out of place here".
The printed name of o_7 is "wet plaid blazer".
Understand "wet plaid blazer" as o_7.
Understand "wet" as o_7.
Understand "plaid" as o_7.
Understand "blazer" as o_7.
The o_7 is on the s_7.


The player is in r_2.

The quest0 completed is a truth state that varies.
The quest0 completed is usually false.

Test quest0_0 with ""

Every turn:
	if quest0 completed is true:
		do nothing;
	else if The o_0 is on the s_4:
		increase the score by 1; [Quest completed]
		Now the quest0 completed is true;

The quest1 completed is a truth state that varies.
The quest1 completed is usually false.

Test quest1_0 with ""


Test quest1_1 with ""


Test quest1_2 with ""

Every turn:
	if quest1 completed is true:
		do nothing;
	else if The o_1 is in the c_2:
		increase the score by 1; [Quest completed]
		Now the quest1 completed is true;
	else if The o_1 is on the s_8:
		increase the score by 1; [Quest completed]
		Now the quest1 completed is true;
	else if The o_1 is in the c_5:
		increase the score by 1; [Quest completed]
		Now the quest1 completed is true;

The quest2 completed is a truth state that varies.
The quest2 completed is usually false.

Test quest2_0 with ""


Test quest2_1 with ""

Every turn:
	if quest2 completed is true:
		do nothing;
	else if The o_2 is in the c_12:
		increase the score by 1; [Quest completed]
		Now the quest2 completed is true;
	else if The o_2 is in the c_6:
		increase the score by 1; [Quest completed]
		Now the quest2 completed is true;

The quest3 completed is a truth state that varies.
The quest3 completed is usually false.

Test quest3_0 with ""

Every turn:
	if quest3 completed is true:
		do nothing;
	else if The o_3 is in the c_10:
		increase the score by 1; [Quest completed]
		Now the quest3 completed is true;

The quest4 completed is a truth state that varies.
The quest4 completed is usually false.

Test quest4_0 with ""

Every turn:
	if quest4 completed is true:
		do nothing;
	else if The o_4 is in the c_7:
		increase the score by 1; [Quest completed]
		Now the quest4 completed is true;

The quest5 completed is a truth state that varies.
The quest5 completed is usually false.

Test quest5_0 with ""


Test quest5_1 with ""

Every turn:
	if quest5 completed is true:
		do nothing;
	else if The o_5 is in the c_1:
		increase the score by 1; [Quest completed]
		Now the quest5 completed is true;
	else if The o_5 is on the s_17:
		increase the score by 1; [Quest completed]
		Now the quest5 completed is true;

The quest6 completed is a truth state that varies.
The quest6 completed is usually false.

Test quest6_0 with ""

Every turn:
	if quest6 completed is true:
		do nothing;
	else if The o_6 is in the c_11:
		increase the score by 1; [Quest completed]
		Now the quest6 completed is true;

The quest7 completed is a truth state that varies.
The quest7 completed is usually false.

Test quest7_0 with ""

Every turn:
	if quest7 completed is true:
		do nothing;
	else if The o_7 is in the c_7:
		increase the score by 1; [Quest completed]
		Now the quest7 completed is true;

Use scoring. The maximum score is 8.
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

