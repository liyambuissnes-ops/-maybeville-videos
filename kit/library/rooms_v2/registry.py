"""Every rooms_v2 room: number, key, group, module, variants (first = default) -> light preset, reference frames."""

_P = dict(day='day_warm', golden='golden', night='night_lamp', dawn='dawn', store='store', garage='garage',
          sun='outdoor_sun', dusk='outdoor_golden', outnight='outdoor_night', snow='snow')

# (n, key, group, module, variants, refs, title)
ROOMS = [
    (1, 'living', 'core', 'rooms_home', ('day', 'golden', 'night'), ('living_controller_25', 'living_controller_60'), 'Living room (controller reel)'),
    (2, 'living_tv', 'core', 'rooms_home', ('day', 'night'), ('living_controller_8', 'living_controller_77'), 'Living room with TV + console'),
    (3, 'kitchen_night', 'core', 'rooms_home', ('night', 'dawn'), ('kitchen_watermelon_42', 'x_dgide_tur8_50'), 'Kitchen at night'),
    (4, 'kitchen_day', 'core', 'rooms_home', ('day', 'golden'), ('x_dgide_tur8_20', 'x_dgide_tur8_80'), 'Kitchen by day (breakfast)'),
    (5, 'dining_birthday', 'core', 'rooms_home', ('day', 'night'), ('tpl_birthday_kid', 'kitchen_watermelon_77'), 'Dining room birthday'),
    (6, 'hallway', 'core', 'rooms_home', ('day', 'night'), ('hallway_onemore_25', 'hall_dadcarried_25'), 'Hallway + front door'),
    (7, 'stairs', 'core', 'rooms_home', ('day', 'night'), ('hall_dadcarried_8', 'hallway_onemore_60'), 'Stairs + upstairs landing'),
    (8, 'entry', 'core', 'rooms_home', ('day', 'golden'), ('hallway_onemore_42', 'x_dgljhp4uwrq_20'), 'Entry with coat hooks'),
    (9, 'nursery', 'bedrooms', 'rooms_bed', ('night', 'dawn', 'day'), ('nursery_10', 'nursery_50'), 'Nursery (first night home)'),
    (10, 'boy_bedroom', 'bedrooms', 'rooms_bed', ('day', 'night'), ('nursery_70', 'x_dgsi64dxp04_50'), "Boy's bedroom"),
    (11, 'girl_bedroom', 'bedrooms', 'rooms_bed', ('day', 'night'), ('x_dgsi64dxp04_20', 'nursery_30'), "Girl's bedroom"),
    (12, 'bunk_room', 'bedrooms', 'rooms_bed', ('night', 'day'), ('x_dgsi64dxp04_80', 'nursery_70'), 'Sibling bunk room'),
    (13, 'teen_bedroom', 'bedrooms', 'rooms_bed', ('night', 'day'), ('x_dgp8zpmolze_50', 'x_dgp8zpmolze_80'), 'Teen bedroom'),
    (14, 'parents_bedroom', 'bedrooms', 'rooms_bed', ('night', 'dawn'), ('x_dfdla8arjft_50', 'x_dgi9iumupt6_20'), "Parents' bedroom"),
    (15, 'grandma_bedroom', 'bedrooms', 'rooms_bed', ('day', 'night'), ('x_dgqywv1unqy_20', 'x_dgi9iumupt6_80'), "Grandma's bedroom"),
    (16, 'kid_night', 'bedrooms', 'rooms_bed', ('night', 'dawn'), ('nursery_90', 'x_dfdla8arjft_80'), "Kid's bedroom with night light"),
    (17, 'bathroom', 'other', 'rooms_other', ('day', 'night'), ('x_dgnal4ryir_50', 'x_dgnal4ryir_20'), 'Bathroom'),
    (18, 'laundry', 'other', 'rooms_other', ('day', 'night'), ('x_dgide_tur8_50',), 'Laundry room'),
    (19, 'office', 'other', 'rooms_other', ('day', 'night'), ('x_dgp8zpmolze_20', 'x_dgllajfo05a_80'), 'Home office / desk corner'),
    (20, 'attic', 'other', 'rooms_other', ('day', 'golden'), ('x_dexkaqgraxp_50',), 'Attic with boxes'),
    (21, 'basement', 'other', 'rooms_other', ('day', 'night'), ('living_controller_42',), 'Basement playroom'),
    (22, 'garage', 'other', 'rooms_other', ('garage', 'night'), ('g_02', 'g_06'), 'Garage with workbench'),
    (23, 'empty_bedroom', 'other', 'rooms_other', ('day', 'golden'), ('x_dgsi64dxp04_50',), 'Empty bedroom after moving out'),
    (24, 'grandma_kitchen', 'grandparents', 'rooms_grand', ('day', 'night'), ('x_dexkaqgraxp_20', 'x_dexkaqgraxp_80'), "Grandma's kitchen"),
    (25, 'grandma_living', 'grandparents', 'rooms_grand', ('day', 'night'), ('x_dgqywv1unqy_50', 'x_dgqywv1unqy_80'), "Grandma's living room"),
    (26, 'grandpa_shed', 'grandparents', 'rooms_grand', ('day', 'golden'), ('g_04',), "Grandpa's shed"),
    (27, 'porch', 'outside', 'rooms_out', ('sun', 'outnight', 'dusk'), ('hall_dadcarried_93', 'x_dgljhp4uwrq_50'), 'Front porch'),
    (28, 'backyard', 'outside', 'rooms_out', ('sun', 'dusk'), ('kitchen_watermelon_8',), 'Backyard with fence + tree'),
    (29, 'backyard_snow', 'outside', 'rooms_out', ('snow', 'outnight'), ('scan_snow',), 'Backyard in snow'),
    (30, 'driveway', 'outside', 'rooms_out', ('sun', 'dusk'), ('kitchen_watermelon_60',), 'Driveway with family car'),
    (31, 'street', 'outside', 'rooms_out', ('sun', 'outnight'), ('kitchen_watermelon_93',), 'Sidewalk + street'),
    (32, 'park', 'outside', 'rooms_out', ('sun', 'dusk'), ('kitchen_watermelon_25',), 'Park with swings + slide'),
    (33, 'bus_stop', 'outside', 'rooms_out', ('sun', 'snow'), ('kitchen_watermelon_93',), 'School bus stop'),
    (34, 'halloween_porch', 'outside', 'rooms_out', ('outnight', 'dusk'), ('hall_dadcarried_93',), 'Halloween porch'),
    (35, 'christmas_living', 'outside', 'rooms_out', ('night', 'day'), ('x_dgi9iumupt6_50', 'x_dgnal4ryir_80'), 'Christmas living room'),
    (36, 'car_back', 'places', 'rooms_places', ('sun', 'outnight'), ('user2_backpack_side',), 'Car back seat'),
    (37, 'car_front', 'places', 'rooms_places', ('outnight', 'sun'), ('user2_backpack_side',), 'Car front seat at night'),
    (38, 'supermarket', 'places', 'rooms_places', ('store',), ('store_snackcart_8', 'store_snackcart_77'), 'Supermarket aisle'),
    (39, 'checkout', 'places', 'rooms_places', ('store',), ('store_snackcart_42', 'store_snackcart_60'), 'Supermarket checkout'),
    (40, 'diner', 'places', 'rooms_places', ('night', 'day'), ('diner_ketchup_25', 'diner_ketchup_77'), 'Diner booth'),
    (41, 'fast_food', 'places', 'rooms_places', ('store', 'night'), ('diner_ketchup_42',), 'Fast food counter'),
    (42, 'doctor', 'places', 'rooms_places', ('store', 'day'), ('x_dgnal4ryir_80',), "Doctor's exam room"),
    (43, 'hospital', 'places', 'rooms_places', ('day', 'night'), ('x_dgnal4ryir_80', 'x_dgnal4ryir_50'), 'Hospital room'),
    (44, 'classroom', 'places', 'rooms_places', ('day', 'golden'), ('x_dgljhp4uwrq_80', 'x_dgoj7exxc9i_50'), 'School classroom'),
    (45, 'school_hall', 'places', 'rooms_places', ('store', 'day'), ('x_dgoj7exxc9i_20',), 'School hallway with lockers'),
    (46, 'cafeteria', 'places', 'rooms_places', ('store', 'day'), ('x_dgoj7exxc9i_80',), 'School cafeteria'),
    (47, 'kindergarten', 'places', 'rooms_places', ('day', 'golden'), ('x_dgljhp4uwrq_80',), 'Kindergarten room'),
    (48, 'ice_cream', 'places', 'rooms_places', ('day', 'dusk_in'), ('diner_ketchup_60',), 'Ice cream shop'),
    (49, 'fair', 'places', 'rooms_places', ('dusk', 'outnight'), ('store_snackcart_93',), 'Fair at golden hour'),
    (50, 'station', 'places', 'rooms_places', ('day', 'golden'), ('x_dgllajfo05a_50',), 'Train station platform'),
    (51, 'downtown', 'places', 'rooms_city', ('sun', 'dusk', 'outnight'), (), 'Downtown avenue (video 010)'),
    (52, 'grow_bedroom', 'bedrooms', 'rooms_011', ('age5', 'age7', 'age10', 'age14', 'age18'), (), 'Bedroom that grows up, night (video 011)'),
]

_P['dusk_in'] = 'golden'
_P.update({'age%d' % a: 'night_lamp' for a in (5, 7, 10, 14, 18)})


def get(key):
    for (n, k, g, mod, var, refs, title) in ROOMS:
        if k == key:
            return dict(n=n, key=k, group=g, module=mod, variants=var, refs=refs, title=title, presets={v: _P.get(v, v) for v in var})
    raise KeyError(key)


GROUPS = ('core', 'bedrooms', 'other', 'grandparents', 'outside', 'places')


def build(key, variant=None):
    """build a room the way every story does: -> (info, variant, spec); spec['anchors'] = named spots (anchors.py)"""
    import importlib, rk, anchors
    info = get(key)
    variant = variant or info['variants'][0]
    del rk.ANCH_LOG[:]
    spec = getattr(importlib.import_module(info['module']), 'build_' + key)(variant)
    rk.finish_pose()
    spec['key'] = key
    spec['anchors'] = anchors.collect(spec)
    return info, variant, spec
