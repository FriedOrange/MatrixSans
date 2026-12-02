# step2.py
# pass this script to FontForge to build the intermediate UFO sources for each style

# Copyright 2024 Brad Neil
# Copying and distribution of this file, with or without modification,
# are permitted in any medium without royalty provided the copyright
# notice and this notice are preserved.  This file is offered as-is,
# without any warranty.

import fontforge

DOT_SIZE = 100
GLYPH_WIDTH = 12
GLYPH_HEIGHT = 12
DESCENT_DOTS = 2
LEFT_SIDE_BEARING = 50
SCREEN_DOT_FACTOR = 0.86
PRINT_DOT_RADIUS = 48.0
MONO_ADVANCE_WIDTH = 600
MAIN_SOURCE = "MatrixSans-MASTER.sfd"
MONO_SOURCE = "MatrixMono-MASTER.sfd"
MONO_TEMP = "temp\\MatrixMono.sfd"
VIDEO_AUX_SOURCE = "MatrixSans-video-aux.sfd"
MONO_VIDEO_AUX_SOURCE = "MatrixMono-video-aux.sfd"
SMOOTH_AUX_SOURCE = "MatrixSans-smooth-aux.sfd"
MONO_SMOOTH_AUX_SOURCE = "MatrixMono-smooth-aux.sfd"
UNLINK_LIST = ["Aring", "Ccedilla", "aring", "ccedilla", "aogonek",
	"Eogonek", "eogonek", "Gcommaaccent", "Iogonek", "iogonek", "Lcommaaccent", "lcommaaccent",
	"Scedilla", "scedilla", "Tcedilla", "tcedilla", "Uogonek", "Scommaaccent",
	"scommaaccent", "Tcommaaccent", "tcommaaccent", "aring.sc", "eogonek.sc", "gcommaaccent.sc",
	"iogonek.sc", "lcommaaccent.sc", "tcedilla.sc", "tcommaaccent.sc", "uogonek.sc", "Ohorn", "ohorn", "Uhorn", "uhorn", "uhorn.sc", "Aringacute", "aringacute", "Abrevetilde", "abrevetilde"]
DOT_GLYPHS = ["dot", "printdot", "screendot", "rasterdot", "rasterdot2", "quarterdot", "concaveTR", "concaveTL", "convexTR", "convexTL", "midTR", "midTL", "chamferTR", "chamferTL", "concaveBR", "concaveBL", "convexBR", "convexBL", "midBR", "midBL", "chamferBR", "chamferBL"]
LSB_FIX_LIST = ["hookabovecomb", "nhookleft", "florin.sc", "uni0E39", "uni0E47", "uni0E4A", "uni0E47.narrow", "uni0E4A.narrow", "uni0E31", "uni0E35", "uni0E36", "uni0E37", "uni0E49", "uni0E4C", "uni0E4E", "uni0E35.narrow", "uni0E36.narrow", "uni0E37.narrow", "uni0E49.narrow"]


def add_names(font, style, suffix=""):
	font.fontname = font.fontname + style + suffix + f"-{font.weight}"
	# font.appendSFNTName("English (US)", 16, font.familyname)
	font.familyname = font.familyname + " " + style + (" " + suffix if suffix else "")
	font.fullname = font.familyname + (" " + font.weight if font.weight != "Regular" else "")
	# font.appendSFNTName("English (US)", 17, style)
	# font.appendSFNTName("English (US)", 21, font.familyname)
	# font.appendSFNTName("English (US)", 22, "Regular")


def get_pattern(font, glyph):
	matrix = [[False]*GLYPH_HEIGHT for _ in range(GLYPH_WIDTH)] # full dots
	if len(font[glyph].references) == 0:
		return matrix, True
	else:
		skip = True # skip glyphs that don't reference "dot"
	for ref, trans, _ in font[glyph].references:
		if ref == "dot":
			skip = False
			x = int(trans[4])
			y = int(trans[5])
			x //= DOT_SIZE
			y = y // DOT_SIZE + DESCENT_DOTS
			matrix[x][y] = True
	return matrix, skip


def segmented_panose(panose):
	new_panose = list(panose)
	new_panose[-2] = 4
	new_panose = tuple(new_panose)
	return new_panose


def clear_dots(font):
	for glyph in DOT_GLYPHS:
		font[glyph].unlinkThisGlyph()
		font[glyph].clear()


def refs_to_dots(font, glyphs):
	def refs_to_dots1(source, x, y, destination):
		for ref, trans, _ in font[source].references:
			x2 = x + trans[4]
			y2 = y + trans[5]
			if ref == "dot":
				font[destination].addReference("dot", (1, 0, 0, 1, x2, y2))
			else:
				refs_to_dots1(ref, x2, y2, destination)
	
	font.createChar(-1, "temp")
	for glyph in glyphs:
		font["temp"].clear()
		font["temp"].width = font[glyph].width
		refs_to_dots1(glyph, 0, 0, "temp")
		font.selection.select("temp")
		font.copy()
		font.selection.select(glyph)
		font.paste()
	font["temp"].clear()


def restore_width(font, glyph, width):
	while font[glyph].width > width:
		font[glyph].left_side_bearing = int(font[glyph].left_side_bearing - 1)
	while font[glyph].width < width:
		font[glyph].left_side_bearing = int(font[glyph].left_side_bearing + DOT_SIZE)


def make_regular(source):
	font = fontforge.open(source)
	clear_dots(font)
	for glyph in UNLINK_LIST:
		font[glyph].unlinkRef() # prevent rendering issues with just-touching components
	font.selection.all()
	font.removeOverlap()
	font.round()
	font.simplify()
	font.round(0.1) # hack: the "dot" glyph is deliberately 1 unit too large so that simplify() produces nicer outlines; this reverses that
	font.fontname = font.fontname + f"-{font.weight}"
	font.save(f"temp\\{font.fontname}.sfd")
	font.close()


def make_screen(source):
	font = fontforge.open(source)
	font.selection.select("screendot")
	font.copy()
	font.selection.select("dot")
	font.paste()
	clear_dots(font)
	add_names(font, "Screen")
	font.uwidth = int(SCREEN_DOT_FACTOR * DOT_SIZE)
	font.os2_strikeysize = int(SCREEN_DOT_FACTOR * DOT_SIZE)
	font.os2_strikeypos += int((DOT_SIZE - font.os2_strikeysize) / 2)
	font.os2_panose = segmented_panose(font.os2_panose)
	font.save(f"temp\\{font.fontname}.sfd")
	font.close()


def make_print(source, name_suffix=""):
	font = fontforge.open(source)
	font.selection.select("printdot")
	font.copy()
	font.selection.select("dot")
	font.paste()
	clear_dots(font)
	add_names(font, "Print", name_suffix)
	font.uwidth = int(PRINT_DOT_RADIUS * 10/6)
	font.os2_strikeysize = int(PRINT_DOT_RADIUS * 10/6)
	font.os2_strikeypos += int((DOT_SIZE - font.os2_strikeysize) / 2)
	font.os2_panose = segmented_panose(font.os2_panose)
	font.save(f"temp\\{font.fontname}.sfd")
	font.close()


def make_video(source, aux_source):
	font = fontforge.open(source)

	# make glyphs with diagonally-touching components directly reference "dot"
	refs_to_dots(font, ["Aogonek", "aogonek.sc"])

	# prepare glyphs with negative left side bearings for processing
	original_widths = {}
	for glyph in LSB_FIX_LIST:
		original_widths[glyph] = font[glyph].width
		font[glyph].left_side_bearing = LEFT_SIDE_BEARING

	video_aux_font = fontforge.open(aux_source)

	for glyph in font:

		# determine where the dots are in each glyph
		matrix, skip = get_pattern(font, glyph)
		if skip:
			continue

		# basic interpolation, Mullard SAA5050 style
		for x in range(GLYPH_WIDTH - 1):
			for y in range(GLYPH_HEIGHT - 1):
				if matrix[x][y] and matrix[x + 1][y + 1] and not (matrix[x + 1][y] or matrix[x][y + 1]):
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, x * DOT_SIZE + DOT_SIZE // 2 + LEFT_SIDE_BEARING, (y - DESCENT_DOTS + 1) * DOT_SIZE))
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, (x + 1) * DOT_SIZE + LEFT_SIDE_BEARING, (y - DESCENT_DOTS) * DOT_SIZE + DOT_SIZE // 2))
				if matrix[x][y + 1] and matrix[x + 1][y] and not (matrix[x][y] or matrix[x + 1][y + 1]):
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, x * DOT_SIZE + DOT_SIZE // 2 + LEFT_SIDE_BEARING, (y - DESCENT_DOTS) * DOT_SIZE + DOT_SIZE // 2))
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, (x + 1) * DOT_SIZE + LEFT_SIDE_BEARING, (y - DESCENT_DOTS + 1) * DOT_SIZE))

	for glyph in video_aux_font:
		video_aux_font.selection.select(glyph)
		video_aux_font.copy()
		font.selection.select(glyph)
		font.paste()

	for glyph in LSB_FIX_LIST:
		restore_width(font, glyph, original_widths[glyph])

	# interpolation done, now finish it off the same as Regular style
	clear_dots(font)

	for glyph in UNLINK_LIST:
		font[glyph].unlinkRef() # prevent rendering issues with just-touching components
	font.selection.all()
	font.removeOverlap()
	font.round()
	font.simplify()
	font.round(0.1)

	add_names(font, "Video")
	font.save(f"temp\\{font.fontname}.sfd")
	font.close()


def make_raster(source):
	font = fontforge.open(source)

	# prepare non-spacing glyphs for processing
	original_widths = {}
	for glyph in LSB_FIX_LIST:
		original_widths[glyph] = font[glyph].width
		if font[glyph].left_side_bearing < 0:
			font[glyph].left_side_bearing = LEFT_SIDE_BEARING

	# make glyphs with touching components directly reference "dot"
	refs_to_dots(font, ["Ohorn", "ohorn", "Uhorn", "uhorn", "uhorn.sc"])

	font.selection.select("rasterdot")
	font.copy()
	font.selection.select("dot")
	font.paste()

	for glyph in font:

		# determine where the dots are in each glyph
		matrix, skip = get_pattern(font, glyph)
		if skip:
			continue

		for j in range(GLYPH_HEIGHT):
			for i in range(GLYPH_WIDTH - 1):
				if matrix[i][j] and matrix[i + 1][j]:
					font[glyph].addReference("rasterdot2", (1, 0, 0, 1, i * DOT_SIZE + LEFT_SIDE_BEARING, (j - DESCENT_DOTS) * DOT_SIZE))

	for glyph in LSB_FIX_LIST:
		restore_width(font, glyph, original_widths[glyph])

	clear_dots(font)
	font.selection.all()
	font.removeOverlap()
	font.simplify()
	add_names(font, "Raster")
	font.uwidth = 80
	font.os2_strikeysize = 80
	font.os2_strikeypos += int((DOT_SIZE - font.os2_strikeysize) / 2)
	font.os2_panose = segmented_panose(font.os2_panose)
	font.save(f"temp\\{font.fontname}.sfd")
	font.close()

	
def make_smooth(source, aux_source):

	font = fontforge.open(source)

	# make glyphs with touching components directly reference "dot"
	refs_to_dots(font, ["Aogonek", "aogonek.sc", "Ohorn", "ohorn", "Uhorn", "uhorn", "uhorn.sc"])

	# prepare glyphs with negative left side bearings for processing
	original_widths = {}
	for glyph in LSB_FIX_LIST:
		original_widths[glyph] = font[glyph].width
		font[glyph].left_side_bearing = LEFT_SIDE_BEARING

	# cell connection (neighbour) criteria, mask, component reference by cell quadrant
	topright = [
		(0b00010000, 0b11111000, "convexTR"),
		(0b00000001, 0b11100011, "chamferTR"),
		(0b01000000, 0b11100000, "midTR"),
		(0b10010000, 0b10111000, "concaveTR"),
	]
	bottomleft = [
		(0b00000001, 0b10001111, "convexBL"),
		(0b00010000, 0b00111110, "chamferBL"),
		(0b00000100, 0b00001110, "midBL"),
		(0b00001001, 0b10001011, "concaveBL"),
	]
	topleft = [
		(0b00000100, 0b10001111, "convexTL"),
		(0b01000000, 0b11100011, "chamferTL"),
		(0b00000001, 0b10000011, "midTL"),
		(0b10000100, 0b10001110, "concaveTL"),
	]
	bottomright = [
		(0b01000000, 0b11111000, "convexBR"),
		(0b00000100, 0b00111110, "chamferBR"),
		(0b00010000, 0b00111000, "midBR"),
		(0b01001000, 0b11101000, "concaveBR"),
	]

	for glyph in font:

		# determine where the dots are in each glyph
		matrix, skip = get_pattern(font, glyph)
		if skip:
			continue # ignore glyphs that don't reference "dot"

		# remove existing (ordinary) "dot" glyphs
		font[glyph].references = tuple(filter(lambda r: r[0] != "dot", font[glyph].references))

		# determine which directions have a connected (neighbouring) dot
		for j in range(GLYPH_HEIGHT - 1, -1, -1):
			for i in range(GLYPH_WIDTH):
				if not matrix[i][j]:
					continue
				connections = 0
				if j < GLYPH_HEIGHT - 1:
					if matrix[i][j + 1]: 
						connections |= 0b10000000
					if i < GLYPH_WIDTH - 1 and matrix[i + 1][j + 1]: 
						connections |= 0b01000000
				if i < GLYPH_WIDTH - 1:
					if matrix[i + 1][j]: 
						connections |= 0b00100000
					if j > 0 and matrix[i + 1][j - 1]: 
						connections |= 0b00010000
				if j > 0:
					if matrix[i][j - 1]: 
						connections |= 0b00001000
					if i > 0 and matrix[i - 1][j - 1]: 
						connections |= 0b00000100
				if i > 0:
					if matrix[i - 1][j]: 
						connections |= 0b00000010
					if j < GLYPH_HEIGHT - 1 and matrix [i - 1][j + 1]: 
						connections |= 0b00000001

				# add quarter blocks depending on matrix cell connections
				for criteria, mask, block in topleft:
					if connections & mask == criteria:
						font[glyph].addReference(block, (1, 0, 0, 1, LEFT_SIDE_BEARING + i * DOT_SIZE, (j - DESCENT_DOTS) * DOT_SIZE))
						break
				else:
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, LEFT_SIDE_BEARING + i * DOT_SIZE, (j - DESCENT_DOTS + 0.5) * DOT_SIZE))
				for criteria, mask, block in topright:
					if connections & mask == criteria:
						font[glyph].addReference(block, (1, 0, 0, 1, LEFT_SIDE_BEARING + i * DOT_SIZE, (j - DESCENT_DOTS) * DOT_SIZE))
						break
				else:
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, LEFT_SIDE_BEARING + (i + 0.5) * DOT_SIZE, (j - DESCENT_DOTS + 0.5) * DOT_SIZE))
				for criteria, mask, block in bottomleft:
					if connections & mask == criteria:
						font[glyph].addReference(block, (1, 0, 0, 1, LEFT_SIDE_BEARING + i * DOT_SIZE, (j - DESCENT_DOTS) * DOT_SIZE))
						break
				else:
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, LEFT_SIDE_BEARING + i * DOT_SIZE, (j - DESCENT_DOTS) * DOT_SIZE))
				for criteria, mask, block in bottomright:
					if connections & mask == criteria:
						font[glyph].addReference(block, (1, 0, 0, 1, LEFT_SIDE_BEARING + i * DOT_SIZE, (j - DESCENT_DOTS) * DOT_SIZE))
						break
				else:
					font[glyph].addReference("quarterdot", (1, 0, 0, 1, LEFT_SIDE_BEARING + (i + 0.5) * DOT_SIZE, (j - DESCENT_DOTS) * DOT_SIZE))

	# replace certain glyphs with manually-designed forms
	smooth_aux_font = fontforge.open(aux_source)
	for glyph in smooth_aux_font:
		smooth_aux_font.selection.select(glyph)
		smooth_aux_font.copy()
		font.selection.select(glyph)
		font.paste()

	for glyph in LSB_FIX_LIST:
		restore_width(font, glyph, original_widths[glyph])

	clear_dots(font)

	for glyph in UNLINK_LIST:
		font[glyph].unlinkRef() # prevent rendering issues with just-touching components
	font.selection.all()
	font.removeOverlap()
	font.round(0.1)
	font.simplify()

	add_names(font, "Smooth")
	font.save(f"temp\\{font.fontname}.sfd")
	font.close()


def make_mono(mono_source, main_source):
	mono_font = fontforge.open(mono_source)
	proportional_font = fontforge.open(main_source)
	glyph_x_offsets = {}
	processed = set()
	
	def merge_glyph(glyph_name):
		# recursively add components so we don't add references to nonexistent glyphs
		for component, _, _ in proportional_font[glyph_name].references:
			if component not in processed:
				merge_glyph(component)
		# print(f"Merging {glyph_name}")

		# add this glyph to the monospaced font
		if glyph_name not in mono_font:
			unicode = proportional_font[glyph_name].unicode
			proportional_font.selection.select(glyph_name)
			proportional_font.copy()
			mono_font.createChar(unicode, glyph_name)
			mono_font.selection.select(glyph_name)
			mono_font.paste()
			mono_font[glyph_name].glyphclass = proportional_font[glyph_name].glyphclass
			if mono_font[glyph_name].width > MONO_ADVANCE_WIDTH:
				mono_font[glyph_name].width = MONO_ADVANCE_WIDTH

		if glyph_name not in processed:
			# adjust x position of references if the component's width < 600
			mono_font[glyph_name].references = tuple(
				(component, (1, 0, 0, 1, x - glyph_x_offsets.get(component, 0), y))
				for component, (_, _, _, _, x, y), _ in mono_font[glyph_name].references
			)
			# new_refs = []
			# for component, (_, _, _, _, x, y), _ in mono_font[glyph_name].references:
			# 	new_refs.append((component, (1, 0, 0, 1, x - glyph_x_offsets.get(component, 0), y)))
			# 	# if component != "dot": print(f"Adjusting component '{component}' by -{glyph_x_offsets.get(component, 0)}")
			# mono_font[glyph_name].references = tuple(new_refs)

			# make narrower glyphs a uniform width
			if proportional_font[glyph_name].width < MONO_ADVANCE_WIDTH:
				offset = (MONO_ADVANCE_WIDTH - proportional_font[glyph_name].width) // (2 * DOT_SIZE) * DOT_SIZE
				# print(f"Widening {glyph_name} with offset {offset}")
				# width_increase = MONO_ADVANCE_WIDTH - mono_font[glyph_name].width
				# mono_font[glyph_name].right_side_bearing = int(mono_font[glyph_name].right_side_bearing + width_increase)
				mono_font[glyph_name].width = MONO_ADVANCE_WIDTH
				mono_font.selection.select(glyph_name)
				mono_font.transform((1, 0, 0, 1, offset, 0), ("noWidth",))
				glyph_x_offsets[glyph_name] = offset

			processed.add(glyph_name)

	for glyph in proportional_font:
		if glyph.endswith(".tnum"):
			continue
		proportional_font[glyph].width = proportional_font[glyph].width
		merge_glyph(glyph)

	mono_font.save(MONO_TEMP)
	mono_font.close()
	proportional_font.close()


def main():
	make_regular(MAIN_SOURCE)
	make_print(MAIN_SOURCE)
	make_raster(MAIN_SOURCE)
	make_screen(MAIN_SOURCE)
	make_video(MAIN_SOURCE, VIDEO_AUX_SOURCE)
	make_smooth(MAIN_SOURCE, SMOOTH_AUX_SOURCE)
	make_mono(MONO_SOURCE, MAIN_SOURCE)
	make_regular(MONO_TEMP)
	make_print(MONO_TEMP)
	make_raster(MONO_TEMP)
	make_screen(MONO_TEMP)
	make_video(MONO_TEMP, MONO_VIDEO_AUX_SOURCE)
	make_smooth(MONO_TEMP, MONO_SMOOTH_AUX_SOURCE)

if __name__ == "__main__":
	main()