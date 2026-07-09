import pygame
import math, copy

pygame.init()
display = pygame.display.Info()
running = True

width, height = display.current_w*2/3, display.current_h*2/3
screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)

from faces import faces
oldfaces = []
oldsize = screen.get_size()
cl = [0.5, 0.5, -3, 0, 0] # x, y, z, yaw, pitch
ol = [i for i in cl]
fov = math.radians(90)
minh = 0
near = 0.01

def getxyscr(x, y, z, fov, surface):
	global near
	width, height = surface.get_size()
	f = (height/2) / math.tan(fov/2)
	d = math.sqrt(x*x + y*y + z*z)
	if z <= near:
		return [False]
	
	xscr = (width / 2) + (x * f / z)
	yscr = (height / 2) - (y * f / z)
	return [True, xscr, yscr, d]

def lerp(a, b, t):
	return (
		a[0] + (b[0]-a[0])*t,
		a[1] + (b[1]-a[1])*t,
		a[2] + (b[2]-a[2])*t,
	)

def clip_near(poly):
	result = []

	for i in range(len(poly)):
		current = poly[i]
		previous = poly[i-1]

		current_inside = current[2] > near
		previous_inside = previous[2] > near

		if previous_inside and current_inside:
			result.append(current)
		
		elif previous_inside and not current_inside:
			t = (near - previous[2]) / (current[2] - previous[2])
			result.append(lerp(previous, current, t))

		elif not previous_inside and current_inside:
			t = (near - previous[2]) / (current[2] - previous[2])
			result.append(lerp(previous, current, t))
			result.append(current)

	return result

def gridify(sizex, sizez, d="y", ofx=0, ofy=0, ofz=0):
	faces = []
	for x in range(-sizex, sizex, 3):
		for z in range(-sizez, sizez, 3):
			if d == "y":
				faces.append(((0, 128, 255), [
					(x+ofx, ofy, z+ofz),
					(x+3+ofx, ofy, z+ofz),
					(x+3+ofx, ofy, z+3+ofz),
					(x+ofx, ofy, z+3+ofz)
				]))
			elif d == "x":
				faces.append(((0, 128, 255), [
					(ofx, x+ofy, z+ofz),
					(ofx, x+3+ofy, z+ofz),
					(ofx, x+3+ofy, z+3+ofz),
					(ofx, x+ofy, z+3+ofz)
				]))
			elif d == "z":
				faces.append(((0, 128, 255), [
					(x+ofx, z+ofy, ofz),
					(x+3+ofx, z+ofy, ofz),
					(x+3+ofx, z+3+ofy, ofz),
					(x+ofx, z+3+ofy, ofz)
				]))
	return faces

if __name__ == "__main__":
	while running:
		width, height = screen.get_size()
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
		keys = pygame.key.get_pressed()

		speed, turn_speed = 0.15, math.radians(1)

		if keys[pygame.K_e]:
			cl[0] += math.sin(-cl[3]) * speed
			cl[2] += math.cos(-cl[3]) * speed

		if keys[pygame.K_d]:
			cl[0] -= math.sin(-cl[3]) * speed
			cl[2] -= math.cos(-cl[3]) * speed

		if keys[pygame.K_f]:
			cl[0] += math.cos(-cl[3]) * speed
			cl[2] -= math.sin(-cl[3]) * speed

		if keys[pygame.K_s]:
			cl[0] -= math.cos(-cl[3]) * speed
			cl[2] += math.sin(-cl[3]) * speed

		if keys[pygame.K_SPACE]:
			cl[1] += speed
		
		if keys[pygame.K_LSHIFT]:
			if cl[1] > 0.5+minh:
				cl[1] -= speed

		if keys[pygame.K_LEFT]:
			cl[3] += turn_speed

		if keys[pygame.K_RIGHT]:
			cl[3] -= turn_speed

		if keys[pygame.K_UP]:
			if cl[4] < math.radians(160):
				cl[4] += turn_speed

		if keys[pygame.K_DOWN]:
			if cl[4] > -math.radians(160):
				cl[4] -= turn_speed

		if keys[pygame.K_F11]:
			pygame.display.toggle_fullscreen()

		if oldfaces != faces or ol != cl or screen.get_size() != oldsize:
			xyscrall = []
			gridxys = []
			ws = 16
			roundup = lambda x: math.ceil(x) if x >=0 else math.floor(x)
			grid = gridify(ws, ws, "y", 0, -1, 0)
			grid += gridify(2, ws, "x", roundup(-ws), 0.9, 0) + gridify(2, ws, "x", roundup(ws/2)+9, 0.9, 0)
			grid += gridify(ws, 2, "z", 0, 0.9, roundup(-ws)) + gridify(ws, 2, "z", 0, 0.9, roundup(ws/2)+9)
			# grid = [
			#	[(-ws, minh-0.1, -ws), (-ws, minh-0.1, ws), (ws, minh-0.1, ws), (ws, minh-0.1, -ws)],
			#	[(-ws, minh-0.1, -ws), (-ws, minh-0.1, ws), (-ws, 5, ws), (-ws, 5, -ws)],
			#	[(-ws, minh-0.1, -ws), (ws, minh-0.1, -ws), (ws, 5, -ws), (-ws, 5, -ws)],
			#	[(ws, minh-0.1, -ws), (ws, minh-0.1, ws), (ws, 5, ws), (ws, 5, -ws)],
			#	[(ws, minh-0.1, ws), (-ws, minh-0.1, ws), (-ws, 5, ws), (ws, 5, ws)]
			#]
			for col, i in grid:
				rels = []
				for j in i:
					relx, rely, relz, yaw, pitch = j[0] - cl[0], j[1] - cl[1], j[2] - cl[2], cl[3], cl[4]
					rot1 = (relx*math.cos(yaw) + relz*math.sin(yaw), rely, (0-relx)*math.sin(yaw) + relz*math.cos(yaw))
					rels.append((rot1[0], rot1[1]*math.cos(pitch) - rot1[2]*math.sin(pitch), rot1[1]*math.sin(pitch) + rot1[2]*math.cos(pitch)))

				if rels == []:
					continue
				depth = sum(v[2] for v in rels) / len(rels)

				rels = clip_near(rels)

				xyscr = []
				for j in rels:
					tmp = getxyscr(j[0], j[1], j[2], fov, screen)
					if tmp[0] == True:
						xyscr.append((tmp[1], tmp[2], tmp[3]))
				if len(xyscr) >= 3:
					xyscr.append(depth)
					gridxys.append((col, xyscr))
			
			for col, i in faces:
				rels = []
				for j in i:
					relx, rely, relz, yaw, pitch = j[0] - cl[0], j[1] - cl[1], j[2] - cl[2], cl[3], cl[4]
					rot1 = (relx*math.cos(yaw) + relz*math.sin(yaw), rely, (0-relx)*math.sin(yaw) + relz*math.cos(yaw))
					rels.append((rot1[0], rot1[1]*math.cos(pitch) - rot1[2]*math.sin(pitch), rot1[1]*math.sin(pitch) + rot1[2]*math.cos(pitch)))

				if rels == []:
					continue
				depth = sum(v[2] for v in rels) / len(rels)

				rels = clip_near(rels)

				xyscr = []
				for j in rels:
					tmp = getxyscr(j[0], j[1], j[2], fov, screen)
					if tmp[0] == True:
						xyscr.append((tmp[1], tmp[2], tmp[3]))
				if len(xyscr) >= 3:
					xyscr.append(depth)
					xyscrall.append((col, xyscr))

			sortedxyscr = gridxys + sorted(xyscrall, key=lambda x: x[-1][-1], reverse=True)
			screen.fill((0,0,0))
			for col, i in sortedxyscr:
				k = []
				for j in i[:-1]:
					k.append((math.trunc(j[0]), math.trunc(j[1])))
				if len(k) >= 3:
					pygame.draw.polygon(screen, (0, 0, 0), k, width=0)
					pygame.draw.polygon(screen, col, k, width=4+min(math.ceil(fov/i[-1]), 14))
			
			pygame.display.update()

			ol = [i for i in cl]
			oldfaces = copy.deepcopy(faces)
			oldsize = screen.get_size()
		
		while cl[3] >= 2*math.pi:
			cl[3] -= 2*math.pi
		while cl[4] >= 2*math.pi:
			cl[4] -= 2*math.pi
		while cl[3] <= -2*math.pi:
			cl[3] += 2*math.pi
		while cl[4] <= -2*math.pi:
			cl[4] += 2*math.pi

pygame.quit()
