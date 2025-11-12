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


The r_0 and the r_1 and the r_2 and the r_3 are rooms.

The internal name of r_0 is "bathroom".
The printed name of r_0 is "-= Bathroom =-".
The bathroom part 0 is some text that varies. The bathroom part 0 is "You find yourself in a bathroom. A normal one.

 You can see a bathroom cabinet.[if c_2 is open and there is something in the c_2] The bathroom cabinet contains [a list of things in the c_2].[end if]".
The bathroom part 1 is some text that varies. The bathroom part 1 is "[if c_2 is open and the c_2 contains nothing] The bathroom cabinet is empty! What a waste of a day![end if]".
The bathroom part 2 is some text that varies. The bathroom part 2 is " You make out [if c_9 is locked]a locked[else if c_9 is open]an opened[otherwise]a closed[end if]".
The bathroom part 3 is some text that varies. The bathroom part 3 is " typical looking pedal bin in the room.[if c_9 is open and there is something in the c_9] The pedal bin contains [a list of things in the c_9].[end if]".
The bathroom part 4 is some text that varies. The bathroom part 4 is "[if c_9 is open and the c_9 contains nothing] The pedal bin is empty! What a waste of a day![end if]".
The bathroom part 5 is some text that varies. The bathroom part 5 is " Look out! It's a- oh, never mind, it's just a toilet. The toilet is white.[if there is something on the s_2] On the toilet you can make out [a list of things on the s_2].[end if]".
The bathroom part 6 is some text that varies. The bathroom part 6 is "[if there is nothing on the s_2] Unfortunately, there isn't a thing on it.[end if]".
The bathroom part 7 is some text that varies. The bathroom part 7 is " You see a shower. Now why would someone leave that there? [if there is something on the s_3]On the shower you can see [a list of things on the s_3].[end if]".
The bathroom part 8 is some text that varies. The bathroom part 8 is "[if there is nothing on the s_3]However, the shower, like an empty shower, has nothing on it.[end if]".
The bathroom part 9 is some text that varies. The bathroom part 9 is " You rest your hand against a wall, but you miss the wall and fall onto a sink. The sink is ordinary.[if there is something on the s_4] On the sink you make out [a list of things on the s_4].[end if]".
The bathroom part 10 is some text that varies. The bathroom part 10 is "[if there is nothing on the s_4] The sink appears to be empty. It would have been so cool if there was stuff on the sink.[end if]".
The bathroom part 11 is some text that varies. The bathroom part 11 is " You can see a toilet roll holder. [if there is something on the s_5]On the toilet roll holder you can see [a list of things on the s_5].[end if]".
The bathroom part 12 is some text that varies. The bathroom part 12 is "[if there is nothing on the s_5]But the thing is empty.[end if]".
The bathroom part 13 is some text that varies. The bathroom part 13 is " You can see a towel rail. The towel rail is usual.[if there is something on the s_6] On the towel rail you can make out [a list of things on the s_6]. It doesn't get more TextWorld than this![end if]".
The bathroom part 14 is some text that varies. The bathroom part 14 is "[if there is nothing on the s_6] But the thing hasn't got anything on it.[end if]".
The bathroom part 15 is some text that varies. The bathroom part 15 is "

You need an exit without a door? You should try going west.".
The description of r_0 is "[bathroom part 0][bathroom part 1][bathroom part 2][bathroom part 3][bathroom part 4][bathroom part 5][bathroom part 6][bathroom part 7][bathroom part 8][bathroom part 9][bathroom part 10][bathroom part 11][bathroom part 12][bathroom part 13][bathroom part 14][bathroom part 15]".

The r_1 is mapped west of r_0.
The internal name of r_1 is "corridor".
The printed name of r_1 is "-= Corridor =-".
The corridor part 0 is some text that varies. The corridor part 0 is "Well, here we are in the corridor.

 Oh wow! Is that what I think it is? It is! It's a shoe cabinet.[if c_3 is open and there is something in the c_3] The shoe cabinet contains [a list of things in the c_3].[end if]".
The corridor part 1 is some text that varies. The corridor part 1 is "[if c_3 is open and the c_3 contains nothing] The shoe cabinet is empty, what a horrible day![end if]".
The corridor part 2 is some text that varies. The corridor part 2 is " You scan the room, seeing a key holder! The key holder is normal.[if there is something on the s_7] On the key holder you see [a list of things on the s_7].[end if]".
The corridor part 3 is some text that varies. The corridor part 3 is "[if there is nothing on the s_7] But the thing is empty, unfortunately. Oh! Why couldn't there just be stuff on it?[end if]".
The corridor part 4 is some text that varies. The corridor part 4 is " You can see an umbrella stand. The umbrella stand is standard.[if there is something on the s_8] On the umbrella stand you see [a list of things on the s_8].[end if]".
The corridor part 5 is some text that varies. The corridor part 5 is "[if there is nothing on the s_8] But the thing is empty. What's the point of an empty umbrella stand?[end if]".
The corridor part 6 is some text that varies. The corridor part 6 is "

There is an exit to the east. Don't worry, there is no door. You need an exit without a door? You should try going north. You don't like doors? Why not try going west, that entranceway is not blocked by one.".
The description of r_1 is "[corridor part 0][corridor part 1][corridor part 2][corridor part 3][corridor part 4][corridor part 5][corridor part 6]".

The r_2 is mapped west of r_1.
The r_3 is mapped north of r_1.
The r_0 is mapped east of r_1.
The internal name of r_2 is "kitchen".
The printed name of r_2 is "-= Kitchen =-".
The kitchen part 0 is some text that varies. The kitchen part 0 is "You find yourself in a kitchen. A normal one.

 You can see [if c_0 is locked]a locked[else if c_0 is open]an opened[otherwise]a closed[end if]".
The kitchen part 1 is some text that varies. The kitchen part 1 is " fridge.[if c_0 is open and there is something in the c_0] The fridge contains [a list of things in the c_0].[end if]".
The kitchen part 2 is some text that varies. The kitchen part 2 is "[if c_0 is open and the c_0 contains nothing] Empty! What kind of nightmare TextWorld is this?[end if]".
The kitchen part 3 is some text that varies. The kitchen part 3 is " You see [if c_1 is locked]a locked[else if c_1 is open]an opened[otherwise]a closed[end if]".
The kitchen part 4 is some text that varies. The kitchen part 4 is " kitchen cupboard.[if c_1 is open and there is something in the c_1] The kitchen cupboard contains [a list of things in the c_1]. There's something strange about this being here, but you can't put your finger on it.[end if]".
The kitchen part 5 is some text that varies. The kitchen part 5 is "[if c_1 is open and the c_1 contains nothing] The kitchen cupboard is empty, what a horrible day![end if]".
The kitchen part 6 is some text that varies. The kitchen part 6 is " If you haven't noticed it already, there seems to be something there by the wall, it's an oven.[if c_4 is open and there is something in the c_4] The oven contains [a list of things in the c_4]. You check the price tag that's still affixed to the oven. Forty bucks?! That's ridiculous! You know my friend, they work for the mayor? I'm sure my friend could get you one of those for 10 bucks![end if]".
The kitchen part 7 is some text that varies. The kitchen part 7 is "[if c_4 is open and the c_4 contains nothing] What a letdown! The oven is empty![end if]".
The kitchen part 8 is some text that varies. The kitchen part 8 is " If you haven't noticed it already, there seems to be something there by the wall, it's a trash can.[if c_5 is open and there is something in the c_5] The trash can contains [a list of things in the c_5]. The light flickers for a second, but nothing else happens.[end if]".
The kitchen part 9 is some text that varies. The kitchen part 9 is "[if c_5 is open and the c_5 contains nothing] What a letdown! The trash can is empty![end if]".
The kitchen part 10 is some text that varies. The kitchen part 10 is " You make out a dishwasher.[if c_7 is open and there is something in the c_7] The dishwasher contains [a list of things in the c_7].[end if]".
The kitchen part 11 is some text that varies. The kitchen part 11 is "[if c_7 is open and the c_7 contains nothing] The dishwasher is empty, what a horrible day![end if]".
The kitchen part 12 is some text that varies. The kitchen part 12 is " Look out! It's a- oh, never mind, it's just a cutlery drawer.[if c_8 is open and there is something in the c_8] The cutlery drawer contains [a list of things in the c_8].[end if]".
The kitchen part 13 is some text that varies. The kitchen part 13 is "[if c_8 is open and the c_8 contains nothing] What a letdown! The cutlery drawer is empty![end if]".
The kitchen part 14 is some text that varies. The kitchen part 14 is " You can see a dining table. The dining table is massive.[if there is something on the s_0] On the dining table you make out [a list of things on the s_0].[end if]".
The kitchen part 15 is some text that varies. The kitchen part 15 is "[if there is nothing on the s_0] But the thing is empty, unfortunately.[end if]".
The kitchen part 16 is some text that varies. The kitchen part 16 is " You see a ladderback chair. [if there is something on the s_9]You see [a list of things on the s_9] on the ladderback chair.[end if]".
The kitchen part 17 is some text that varies. The kitchen part 17 is "[if there is nothing on the s_9]The ladderback chair appears to be empty. Hm. Oh well[end if]".
The kitchen part 18 is some text that varies. The kitchen part 18 is "

There is an exit to the east.".
The description of r_2 is "[kitchen part 0][kitchen part 1][kitchen part 2][kitchen part 3][kitchen part 4][kitchen part 5][kitchen part 6][kitchen part 7][kitchen part 8][kitchen part 9][kitchen part 10][kitchen part 11][kitchen part 12][kitchen part 13][kitchen part 14][kitchen part 15][kitchen part 16][kitchen part 17][kitchen part 18]".

The r_1 is mapped east of r_2.
The internal name of r_3 is "livingroom".
The printed name of r_3 is "-= Livingroom =-".
The livingroom part 0 is some text that varies. The livingroom part 0 is "You make another one of your grand eccentric entrances into a livingroom.

 You can see [if c_6 is locked]a locked[else if c_6 is open]an opened[otherwise]a closed[end if]".
The livingroom part 1 is some text that varies. The livingroom part 1 is " wastepaper basket, which looks ordinary, close by.[if c_6 is open and there is something in the c_6] The wastepaper basket contains [a list of things in the c_6].[end if]".
The livingroom part 2 is some text that varies. The livingroom part 2 is "[if c_6 is open and the c_6 contains nothing] What a letdown! The wastepaper basket is empty![end if]".
The livingroom part 3 is some text that varies. The livingroom part 3 is " You can see a sofa. The sofa is comfy.[if there is something on the s_1] On the sofa you see [a list of things on the s_1].[end if]".
The livingroom part 4 is some text that varies. The livingroom part 4 is "[if there is nothing on the s_1] Unfortunately, there isn't a thing on it.[end if]".
The livingroom part 5 is some text that varies. The livingroom part 5 is " You see a TV stand. The TV stand is ordinary.[if there is something on the s_10] On the TV stand you see [a list of things on the s_10].[end if]".
The livingroom part 6 is some text that varies. The livingroom part 6 is "[if there is nothing on the s_10] But the thing is empty.[end if]".
The livingroom part 7 is some text that varies. The livingroom part 7 is " You bend down to tie your shoe. When you stand up, you notice an end table. The end table is wooden.[if there is something on the s_11] On the end table you can make out [a list of things on the s_11].[end if]".
The livingroom part 8 is some text that varies. The livingroom part 8 is "[if there is nothing on the s_11] But the thing is empty. Oh! Why couldn't there just be stuff on it?[end if]".
The livingroom part 9 is some text that varies. The livingroom part 9 is "

You need an exit without a door? You should try going south.".
The description of r_3 is "[livingroom part 0][livingroom part 1][livingroom part 2][livingroom part 3][livingroom part 4][livingroom part 5][livingroom part 6][livingroom part 7][livingroom part 8][livingroom part 9]".

The r_1 is mapped south of r_3.

The c_0 and the c_1 and the c_2 and the c_3 and the c_4 and the c_5 and the c_6 and the c_7 and the c_8 and the c_9 are containers.
The c_0 and the c_1 and the c_2 and the c_3 and the c_4 and the c_5 and the c_6 and the c_7 and the c_8 and the c_9 are privately-named.
The f_0 and the f_1 are foods.
The f_0 and the f_1 are privately-named.
The o_5 and the o_6 and the o_0 and the o_1 and the o_2 and the o_3 and the o_4 and the o_7 are object-likes.
The o_5 and the o_6 and the o_0 and the o_1 and the o_2 and the o_3 and the o_4 and the o_7 are privately-named.
The r_0 and the r_1 and the r_2 and the r_3 are rooms.
The r_0 and the r_1 and the r_2 and the r_3 are privately-named.
The s_0 and the s_1 and the s_10 and the s_11 and the s_2 and the s_3 and the s_4 and the s_5 and the s_6 and the s_7 and the s_8 and the s_9 are supporters.
The s_0 and the s_1 and the s_10 and the s_11 and the s_2 and the s_3 and the s_4 and the s_5 and the s_6 and the s_7 and the s_8 and the s_9 are privately-named.
The slot_0 and the slot_1 and the slot_10 and the slot_11 and the slot_12 and the slot_13 and the slot_14 and the slot_15 and the slot_16 and the slot_17 and the slot_18 and the slot_19 and the slot_2 and the slot_3 and the slot_4 and the slot_5 and the slot_6 and the slot_7 and the slot_8 and the slot_9 are things.
The slot_0 and the slot_1 and the slot_10 and the slot_11 and the slot_12 and the slot_13 and the slot_14 and the slot_15 and the slot_16 and the slot_17 and the slot_18 and the slot_19 and the slot_2 and the slot_3 and the slot_4 and the slot_5 and the slot_6 and the slot_7 and the slot_8 and the slot_9 are privately-named.

The description of c_0 is "The [noun] looks manageable. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_0 is "fridge".
Understand "fridge" as c_0.
The c_0 is in r_2.
The c_0 is open.
The description of c_1 is "The [noun] looks noble. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_1 is "kitchen cupboard".
Understand "kitchen cupboard" as c_1.
Understand "kitchen" as c_1.
Understand "cupboard" as c_1.
The c_1 is in r_2.
The c_1 is open.
The description of c_2 is "The [noun] looks ominous. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to break open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_2 is "bathroom cabinet".
Understand "bathroom cabinet" as c_2.
Understand "bathroom" as c_2.
Understand "cabinet" as c_2.
The c_2 is in r_0.
The c_2 is open.
The description of c_3 is "The [noun] looks manageable. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_3 is "shoe cabinet".
Understand "shoe cabinet" as c_3.
Understand "shoe" as c_3.
Understand "cabinet" as c_3.
The c_3 is in r_1.
The c_3 is open.
The description of c_4 is "The [noun] looks ominous. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_4 is "oven".
Understand "oven" as c_4.
The c_4 is in r_2.
The c_4 is open.
The description of c_5 is "The [noun] looks sturdy. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_5 is "trash can".
Understand "trash can" as c_5.
Understand "trash" as c_5.
Understand "can" as c_5.
The c_5 is in r_2.
The c_5 is open.
The description of c_6 is "The [noun] looks imposing. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_6 is "wastepaper basket".
Understand "wastepaper basket" as c_6.
Understand "wastepaper" as c_6.
Understand "basket" as c_6.
The c_6 is in r_3.
The c_6 is open.
The description of c_7 is "The [noun] looks hefty. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to break open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_7 is "dishwasher".
Understand "dishwasher" as c_7.
The c_7 is in r_2.
The c_7 is open.
The description of c_8 is "The [noun] looks ominous. [if open]It is open.[else if locked]It is locked.[otherwise]It is closed.[end if]".
The printed name of c_8 is "cutlery drawer".
Understand "cutlery drawer" as c_8.
Understand "cutlery" as c_8.
Understand "drawer" as c_8.
The c_8 is in r_2.
The c_8 is open.
The description of c_9 is "The [noun] looks grand. [if open]You can see inside it.[else if locked]There is a lock on it and seems impossible to open.[otherwise]You can't see inside it because the lid's in your way.[end if]".
The printed name of c_9 is "pedal bin".
Understand "pedal bin" as c_9.
Understand "pedal" as c_9.
Understand "bin" as c_9.
The c_9 is in r_0.
The c_9 is open.
The description of s_0 is "The [noun] is undependable.".
The printed name of s_0 is "dining table".
Understand "dining table" as s_0.
Understand "dining" as s_0.
Understand "table" as s_0.
The s_0 is in r_2.
The description of s_1 is "The [noun] is wobbly.".
The printed name of s_1 is "sofa".
Understand "sofa" as s_1.
The s_1 is in r_3.
The description of s_10 is "The [noun] is an unstable piece of junk.".
The printed name of s_10 is "TV stand".
Understand "TV stand" as s_10.
Understand "TV" as s_10.
Understand "stand" as s_10.
The s_10 is in r_3.
The description of s_11 is "The [noun] is shaky.".
The printed name of s_11 is "end table".
Understand "end table" as s_11.
Understand "end" as s_11.
Understand "table" as s_11.
The s_11 is in r_3.
The description of s_2 is "The [noun] is undependable.".
The printed name of s_2 is "toilet".
Understand "toilet" as s_2.
The s_2 is in r_0.
The description of s_3 is "The [noun] is wobbly.".
The printed name of s_3 is "shower".
Understand "shower" as s_3.
The s_3 is in r_0.
The description of s_4 is "The [noun] is stable.".
The printed name of s_4 is "sink".
Understand "sink" as s_4.
The s_4 is in r_0.
The description of s_5 is "The [noun] is wobbly.".
The printed name of s_5 is "toilet roll holder".
Understand "toilet roll holder" as s_5.
Understand "toilet" as s_5.
Understand "roll" as s_5.
Understand "holder" as s_5.
The s_5 is in r_0.
The description of s_6 is "The [noun] is solidly built.".
The printed name of s_6 is "towel rail".
Understand "towel rail" as s_6.
Understand "towel" as s_6.
Understand "rail" as s_6.
The s_6 is in r_0.
The description of s_7 is "The [noun] is unstable.".
The printed name of s_7 is "key holder".
Understand "key holder" as s_7.
Understand "key" as s_7.
Understand "holder" as s_7.
The s_7 is in r_1.
The description of s_8 is "The [noun] is undependable.".
The printed name of s_8 is "umbrella stand".
Understand "umbrella stand" as s_8.
Understand "umbrella" as s_8.
Understand "stand" as s_8.
The s_8 is in r_1.
The description of s_9 is "The [noun] is balanced.".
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
The description of slot_16 is "".
The printed name of slot_16 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_17 is "".
The printed name of slot_17 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_18 is "".
The printed name of slot_18 is "".
When play begins, increase the carrying capacity of the player by 1..
The description of slot_19 is "".
The printed name of slot_19 is "".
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
The description of f_0 is "The [noun] looks delectable.".
The printed name of f_0 is "pork chop".
Understand "pork chop" as f_0.
Understand "pork" as f_0.
Understand "chop" as f_0.
The f_0 is in the c_1.
The description of o_5 is "The [noun] is cheap looking.".
The printed name of o_5 is "clean cleaver".
Understand "clean cleaver" as o_5.
Understand "clean" as o_5.
Understand "cleaver" as o_5.
The o_5 is in the c_3.
The description of o_6 is "The [noun] is modern.".
The printed name of o_6 is "dirty ladle".
Understand "dirty ladle" as o_6.
Understand "dirty" as o_6.
Understand "ladle" as o_6.
The o_6 is in the c_3.
The description of f_1 is "You couldn't pay me to eat that [noun].".
The printed name of f_1 is "bottle of cold water".
Understand "bottle of cold water" as f_1.
Understand "bottle" as f_1.
Understand "cold" as f_1.
Understand "water" as f_1.
The f_1 is on the s_0.
The description of o_0 is "The [noun] is cheap looking.".
The printed name of o_0 is "clean pot".
Understand "clean pot" as o_0.
Understand "clean" as o_0.
Understand "pot" as o_0.
The o_0 is on the s_0.
The description of o_1 is "The [noun] appears out of place here".
The printed name of o_1 is "white sneakers".
The indefinite article of o_1 is "a pair of".
Understand "white sneakers" as o_1.
Understand "white" as o_1.
Understand "sneakers" as o_1.
The o_1 is on the s_11.
The description of o_2 is "The [noun] is modern.".
The printed name of o_2 is "hiking boots".
The indefinite article of o_2 is "a pair of".
Understand "hiking boots" as o_2.
Understand "hiking" as o_2.
Understand "boots" as o_2.
The o_2 is on the s_1.
The description of o_3 is "The [noun] seems out of place here".
The printed name of o_3 is "newspaper".
Understand "newspaper" as o_3.
The o_3 is on the s_1.
The description of o_4 is "The [noun] is clean.".
The printed name of o_4 is "dirty plate".
Understand "dirty plate" as o_4.
Understand "dirty" as o_4.
Understand "plate" as o_4.
The o_4 is on the s_10.
The description of o_7 is "The [noun] is clean.".
The printed name of o_7 is "black moccasins".
The indefinite article of o_7 is "a pair of".
Understand "black moccasins" as o_7.
Understand "black" as o_7.
Understand "moccasins" as o_7.
The o_7 is on the s_11.


The player is in r_2.

The quest0 completed is a truth state that varies.
The quest0 completed is usually false.

Test quest0_0 with ""

Every turn:
	if quest0 completed is true:
		do nothing;
	else if The o_0 is in the c_1:
		increase the score by 1; [Quest completed]
		Now the quest0 completed is true;

The quest1 completed is a truth state that varies.
The quest1 completed is usually false.

Test quest1_0 with ""

Every turn:
	if quest1 completed is true:
		do nothing;
	else if The o_1 is in the c_3:
		increase the score by 1; [Quest completed]
		Now the quest1 completed is true;

The quest2 completed is a truth state that varies.
The quest2 completed is usually false.

Test quest2_0 with ""

Every turn:
	if quest2 completed is true:
		do nothing;
	else if The o_2 is in the c_3:
		increase the score by 1; [Quest completed]
		Now the quest2 completed is true;

The quest3 completed is a truth state that varies.
The quest3 completed is usually false.

Test quest3_0 with ""

Every turn:
	if quest3 completed is true:
		do nothing;
	else if The o_3 is on the s_11:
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

Every turn:
	if quest5 completed is true:
		do nothing;
	else if The o_5 is in the c_8:
		increase the score by 1; [Quest completed]
		Now the quest5 completed is true;

The quest6 completed is a truth state that varies.
The quest6 completed is usually false.

Test quest6_0 with ""

Every turn:
	if quest6 completed is true:
		do nothing;
	else if The f_0 is in the c_0:
		increase the score by 1; [Quest completed]
		Now the quest6 completed is true;

The quest7 completed is a truth state that varies.
The quest7 completed is usually false.

Test quest7_0 with ""

Every turn:
	if quest7 completed is true:
		do nothing;
	else if The f_1 is in the c_0:
		increase the score by 1; [Quest completed]
		Now the quest7 completed is true;

The quest8 completed is a truth state that varies.
The quest8 completed is usually false.

Test quest8_0 with ""

Every turn:
	if quest8 completed is true:
		do nothing;
	else if The o_6 is in the c_7:
		increase the score by 1; [Quest completed]
		Now the quest8 completed is true;

The quest9 completed is a truth state that varies.
The quest9 completed is usually false.

Test quest9_0 with ""

Every turn:
	if quest9 completed is true:
		do nothing;
	else if The o_7 is in the c_3:
		increase the score by 1; [Quest completed]
		Now the quest9 completed is true;

Use scoring. The maximum score is 10.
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

