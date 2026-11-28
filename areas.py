# An area is a tuple (x0: pos int, y0: pos int, cx: pos int, cy: pos int, rel: bool)
# Areas can be relative or absolute

def defaulted(val, default):
	if val == None:
		return default
	return val

def _slice_axis(i0, ci, b0, cb):

	if i0 < b0:
		trunc = b0 - i0
		i0 = b0
		ci = ci - trunc

	if ci < 0:
		return i0, 0

	if cb == None:
		return i0, ci
		
	return i0, min(ci, cb - (i0 - b0))

def _create(x0, y0, cx, cy, rel):

	x0, cx = _slice_axis(x0, cx, 0, None)
	y0, cy = _slice_axis(y0, cy, 0, None)
	rel = rel == True

	return x0, y0, cx, cy, rel

def create_relative(x0, y0, cx, cy):
	return _create(x0, y0, cx, cy, True)

def create_absolute(x0, y0, cx, cy):
	return _create(x0, y0, cx, cy, False)

def force_absolute(ctx):
	x0, y0, cx, cy, rel = ctx
	if rel:
		ctx = _create(x0, y0, cx, cy, False)
	return ctx

def get_base_area(base, sub):
	bx0, by0, bcx, bcy, brel = base
	sx0, sy0, scx, scy, srel = sub
	
	if srel:
		x0, cx =_slice_axis(bx0 + sx0, scx, bx0, bcx)
		y0, cy =_slice_axis(by0 + sy0, scy, by0, bcy)
	else:
		x0, cx =_slice_axis(sx0, scx, bx0, bcx)
		y0, cy =_slice_axis(sy0, scy, by0, bcy)

	return _create(x0, y0, cx, cy, brel)

def is_in(pos, area):
	x, y = pos
	x0, y0, cx, cy, _ = area

	return not (x < x0 or x >= x0 + cx or y < y0 or y >= y0 + cy)

def get_base_pos(pos, area):
	x, y = pos
	x0, y0, cx, cy, _ = area

	return min(x0 + max(x, 0), cx), min(y0 + max(y, 0), cy)

def divide_into(area, col_count, row_count, fill):
	x0, y0, cx, cy, rel = area

	sx = (cx / col_count) // 1
	sy = (cy / row_count) // 1
	
	extra_x = 0
	if fill:
		extra_x = cx - sx * col_count

	sub_areas = []
	if (rel):
		tx = 0
	else:
		tx = x0
	for x in range(0, col_count):
		tdx = sx
		if extra_x > 0:
			tdx = tdx + 1
			extra_x = extra_x - 1

		extra_y = 0
		if fill:
			extra_y = cy - sy * row_count

		if (rel):
			ty = 0
		else:
			ty = y0
		for y in range(0, row_count):
			tdy = sy
			if extra_y > 0:
				tdy = tdy + 1
				extra_y = extra_y - 1
				
			sub_areas.append(_create(tx, ty, tdx, tdy, rel))
			ty = ty + tdy

		tx = tx + tdx

	return sub_areas

def divide(area, min_cx, min_cy, max_areas, fill):
	x0, y0, cx, cy, rel = area

	max_col_count = cx // min_cx
	max_row_count = cy // min_cy

	best_area_count = 0
	best_total_area = 0
	best_cols = 0
	best_rows = 0
	
	for cols in range(max_col_count, 0, -1):
		for rows in range(max_row_count, 0, -1):
			if rows * cols > max_areas:
				continue

			nx = cx // cols
			ny = cy // rows
			if nx < 1 or ny < 1:
				continue
			ac = cols * rows
			ta = ac * nx * ny
			if ac > best_area_count or ac == best_area_count and ta > best_total_area:
				best_area_count = ac
				best_total_area = ta
				best_cols = cols
				best_rows = rows

	if best_area_count == 0:
		return [area]

	return divide_into(area, best_cols, best_rows, fill)