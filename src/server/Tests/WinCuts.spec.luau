-- The paid win cutscenes (Shared/Cinema/WinCuts, shop overhaul 2026-10-21): each one's clip exists and is as long as the
-- cutscene (one rebuilt as a scene: its shot is), its shots and beats run in order inside it, every event is one WinCinema knows and names something on
-- the set, every sound is a slot; and the shop sells the free one and two or three paid per side, each pointing at its own,
-- each paid one told for the other side too (its `cross`).

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Index = require(Shared:WaitForChild("Anim"):WaitForChild("Clips"):WaitForChild("Index")) :: any
local Assets = require(Shared:WaitForChild("Assets"))
local Cosmetics = require(Shared:WaitForChild("Cosmetics"))
local Shots = Shared:WaitForChild("Cinema"):WaitForChild("Shots")
local WinCuts = require(Shared:WaitForChild("Cinema"):WaitForChild("WinCuts")) :: any

-- (Presentation/WinCinema's ACTS: the client's, so named here)
local ACTS = {
	show = true,
	close = true,
	dim = true,
	lean = true,
	out = true,
	flash = true,
	pages = true,
	cityOut = true,
	cityOn = true,
	sunOut = true,
	pagesHang = true,
	snap = true,
	hold = true,
	drop = true,
	stamp = true,
	tip = true,
	shatter = true,
	glow = true,
	ignite = true,
	char = true,
	fling = true,
	text = true,
	scorch = true,
	fx = true,
	hide = true,
	collar = true,
	pull = true,
	spark = true,
	blast = true,
}
local NAMELESS = {
	pages = true,
	cityOut = true,
	cityOn = true,
	sunOut = true,
	pagesHang = true,
	snap = true,
	glow = true,
	scorch = true,
	fx = true,
	collar = true,
	pull = true,
	spark = true,
	blast = true,
}
-- (what the "collar" act puts on the star)
local WORN = { Collar = true, PinRing = true, PinRod = true }
-- (an "fx" event's kinds: WinCinema's FX; it plays at a `place` or on something on the set or the star's body)
local FX_KINDS = {
	impact = true,
	glint = true,
	pillar = true,
	wave = true,
	bolt = true,
	light = true,
	sparks = true,
	bloom = true,
	ring = true,
	dust = true,
	embers = true,
	motes = true,
	ash = true,
	drizzle = true,
}
local BODY = {
	Head = true,
	Torso = true,
	["Right Arm"] = true,
	["Left Arm"] = true,
	["Right Leg"] = true,
	["Left Leg"] = true,
}

return function(t)
	local describe, it, expect = t.describe, t.it, t.expect

	local function vec(v: any): boolean
		return type(v) == "table" and #v == 3 and type(v[1]) == "number"
	end

	describe("WinCuts", function()
		it("gives every cutscene its clip, its shots and beats in order inside it", function()
			for name, cut in pairs(WinCuts) do
				local entry = Index[cut.clip]
				expect(entry ~= nil).to.equal(true)
				expect(cut.side == "coven" or cut.side == "bureau").to.equal(true)
				if cut.scene then
					-- (rebuilt as a scene: a shot of its own, as long as the server allows for)
					local module = Shots:FindFirstChild(cut.shot)
					expect(module ~= nil).to.equal(true)
					expect(math.abs((require(module) :: any).length - cut.length) < 0.01).to.equal(true)
					continue
				end
				expect(math.abs((entry and entry.length or 0) - cut.length) < 0.01).to.equal(true)
				for _, extra in ipairs(cut.extras or {}) do
					local other = Index[extra.clip]
					expect(other ~= nil and math.abs(other.length - cut.length) < 0.01).to.equal(true)
				end
				local last = -1
				for _, shot in ipairs(cut.shots) do
					expect(shot.at >= last and shot.at < cut.length).to.equal(true)
					last = shot.at
					expect(vec(shot.eye) and vec(shot.look)).to.equal(true)
					expect(shot.fov >= 10 and shot.fov <= 90).to.equal(true)
				end
				for _, beat in ipairs(cut.beats or {}) do
					expect(beat.at >= 0 and beat.at < cut.length).to.equal(true)
				end
				expect(type(name)).to.equal("string")
			end
		end)
		it("makes every event one the player knows, about something on the set", function()
			for name, cut in pairs(WinCuts) do
				local named = {}
				for _, spec in ipairs(cut.parts or {}) do
					if spec.name then
						named[spec.name] = true
					end
				end
				for _, spec in ipairs(cut.props or {}) do
					if spec.name then
						named[spec.name] = true
					end
				end
				for _, event in ipairs(cut.events or {}) do
					if not ACTS[event.act] then
						error(name .. ": an unknown act " .. tostring(event.act))
					end
					expect(event.at >= 0 and event.at < cut.length).to.equal(true)
					if not NAMELESS[event.act] then
						local targets = event.targets or { event.target }
						for _, target in ipairs(targets) do
							if not named[target] then
								error(
									name
										.. ": "
										.. tostring(event.act)
										.. " names nothing on the set: "
										.. tostring(target)
								)
							end
						end
					end
					if event.act == "fx" then
						if not FX_KINDS[event.kind] then
							error(name .. ": an unknown effect " .. tostring(event.kind))
						end
						local on = event.on
						if not (vec(event.place) or (on and (named[on] or BODY[on] or WORN[on]))) then
							error(name .. ": an effect at nothing: " .. tostring(event.kind) .. " " .. tostring(on))
						end
						if event.kind == "bolt" then
							expect(vec(event.to)).to.equal(true)
						end
					end
					if event.act == "snap" or event.act == "scorch" then
						expect(cut.strings[event.index] ~= nil).to.equal(true)
						if event.act == "snap" then
							expect(named[event.toward] == true).to.equal(true)
						end
					end
				end
				for _, cue in ipairs(cut.sounds or {}) do
					expect((Assets.sfx :: any)[cue.slot] ~= nil).to.equal(true)
				end
			end
		end)
		it("sells the free ending and paid ones on each side, each pointing at its own cutscene", function()
			local sides = { coven = { free = 0, paid = 0 }, bureau = { free = 0, paid = 0 } }
			for _, item in ipairs(Cosmetics.ofKind("win")) do
				local side = sides[item.side]
				expect(side ~= nil).to.equal(true)
				expect(Cosmetics.slotOf(item)).to.equal(if item.side == "coven" then "winCoven" else "winBureau")
				if item.source == "free" then
					side.free += 1
					expect(item.cut).to.equal(nil)
				else
					side.paid += 1
					local cut = WinCuts[item.cut]
					expect(cut ~= nil).to.equal(true)
					expect(cut and cut.side).to.equal(item.side)
					expect(cut and cut.clip).to.equal(item.clip)
					-- (and the same scene told for the other side: its own cutscene, of that side)
					local cross = WinCuts[item.cross]
					expect(cross ~= nil).to.equal(true)
					expect(cross and cross.side ~= item.side).to.equal(true)
				end
			end
			expect(sides.coven.free == 1 and sides.coven.paid == 3).to.equal(true)
			expect(sides.bureau.free == 1 and sides.bureau.paid == 2).to.equal(true)
		end)
	end)
end
