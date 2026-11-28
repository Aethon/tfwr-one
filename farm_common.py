from common import *
import map
import areas
import contexts
import farm_context

NO_COSTS = (0, 0, {})

# # ensure the ground has a minimum amount of water
# def water(min):
# 	if (get_water() < min and num_items(Items.Water) > 0):
# 		use_item(Items.Water)

# harvest everything on the farm directly
def gather_all():
	for x in range(get_world_size()):
		for y in range(get_world_size()):
			move_to(x, y)                    
			if can_harvest():
				harvest()

def plant_crop(ctx, plant):
	if not plant():
		return False
	if farm_context.use_fertilizer(ctx) and num_items(Items.Fertilizer) > 0:
		use_item(Items.Fertilizer)
	water = farm_context.water_to(ctx)
	if water > 0 and num_items(Items.Water) > 0 and get_water() < water:
		use_item(Items.Water)
	return True

# harvest, adding a companion if needed
# (note: not using a map here due to circular references)
def harvest_with_companion(ctx, force, no_everplants):
	import farm_hay
	import farm_wood
	import farm_carrots
	
	if not force:
		if not can_harvest():
			return False

	cr = get_companion()
	if cr != None:
		comp, pos = cr
		if areas.is_in(pos, contexts.get_area(ctx)):
			x = get_pos_x()
			y = get_pos_y()
			map.move_to_pos(pos)
			entity_type = get_entity_type()
			if entity_type not in no_everplants and entity_type != comp:
				harvest()
				if comp == Entities.Grass:
					farm_hay.plant_grass()
				elif comp == Entities.Bush:
					farm_wood.plant_bush()
				elif comp == Entities.Tree:
					farm_wood.plant_tree()
				elif comp == Entities.Carrot:
					farm_carrots.plant_carrots()
				else:
					print("?!")
			map.move_to(x, y)
		
	return harvest()
	

def get_unlock_yield(unlock):
	return 2**(num_unlocked(unlock) - 1)

# Gets the yield factor for a plot that has its correct companion planted at harvest time.
def get_polyculture_yield():
	num = num_unlocked(Unlocks.Polyculture)
	if num == 0:
		return 1
	return 5 * 2**(num - 1)

def calculate_plots_to_farm(ctx, to_count, item, unlock, yield_factor, uses_polyculture):
	have = num_items(item)
	if to_count == None:
		to_count = have + 1
	elif to_count < have:
		return 0, 0

	if uses_polyculture:
		pc_yield = get_polyculture_yield()
	else:
		pc_yield = 1

	_, _, cx, cy, _ = contexts.get_area(ctx)

	plot_yield = get_unlock_yield(unlock) * pc_yield * yield_factor
	total_plots_needed = ceil((to_count - have) / plot_yield)
	total_crops_needed = ceil(total_plots_needed / cx * cy)
	total_plots = total_crops_needed * cx * cy
	return total_plots, have + total_plots * plot_yield

_item_info = {
	Items.Hay: ("hay", Hats.Straw_Hat),
	Items.Wood: ("wood", Hats.Golden_Tree_Hat),
	Items.Carrot: ("carrots", Hats.Golden_Carrot_Hat),
	Items.Pumpkin: ("pumpkins", Hats.Golden_Pumpkin_Hat),
	Items.Power: ("power", Hats.Golden_Sunflower_Hat),
	Items.Weird_Substance: ("weird substance", Hats.Wizard_Hat),
	Items.Cactus: ("cactus", Hats.Golden_Cactus_Hat),
	Items.Bone: ("bones", Hats.The_Farmers_Remains),
	Items.Gold: ("gold", Hats.Gold_Hat) 
}

def announce_crop(item, to_count):
	crop_name, hat = _item_info[item]
	do_a_flip()
	print("Farming", crop_name, "to", format_number(to_count))
	change_hat(hat)
	do_a_flip()