-- Plays every cutscene or effect in the booth's catalogue and writes down, for each, how long it ran, whether it ended by itself, every
-- sound that started and when, how many emitters it made, and the errors and warnings (2026-12-24: it found a win that crashed at its
-- climax and a death with no sound at all). A LocalScript in the playing client's PlayerScripts beside Client: put in through a private
-- rojo build, never into the place. Set workspace's SweepGo to "scenes", "writing", "small" (all that is not a whole scene) or
-- " id id " (with the spaces); SweepNow says DONE at the end; the results are StringValues in workspace.SweepOut.
-- Fields: ok | why | len | ran | ended | fx | blank | seconds:sound:id:volume ... | ERR ...

local LP = game.Players.LocalPlayer
local Log = game:GetService("LogService")
while not workspace:GetAttribute("SweepGo") do
	task.wait(0.2)
end
local Client = LP.PlayerScripts:WaitForChild("Client")
local Booth = require(Client.Debug.FxBooth)
local out = Instance.new("Folder")
out.Name = "SweepOut"
out.Parent = workspace
local rec
local seen = setmetatable({}, { __mode = "k" })
local function watch(d)
	if d:IsA("Sound") and not seen[d] then
		seen[d] = true
		d.Played:Connect(function()
			if rec then
				table.insert(rec.sounds, { os.clock() - rec.t0, d.Name, d.SoundId, d.Volume, d.IsLoaded })
			end
		end)
		if d.Playing and rec then
			table.insert(rec.sounds, { os.clock() - rec.t0, d.Name, d.SoundId, d.Volume, d.IsLoaded })
		end
	elseif rec and (d:IsA("ParticleEmitter") or d:IsA("Beam") or d:IsA("Trail")) then
		rec.fx += 1
		if d.Texture == "" and not d:IsA("Trail") and not d:IsA("Beam") then
			rec.blank += 1
		end
	end
end
for _, d in game:GetDescendants() do
	pcall(watch, d)
end
game.DescendantAdded:Connect(function(d)
	pcall(watch, d)
end)
Log.MessageOut:Connect(function(m, k)
	if rec and (k == Enum.MessageType.MessageError or k == Enum.MessageType.MessageWarning) and #rec.errs < 6 then
		table.insert(rec.errs, string.sub(m, 1, 220))
	end
end)
while true do
	local want = workspace:GetAttribute("SweepGo")
	out:ClearAllChildren()
	for _, e in Booth.list() do
		if
			(want == "scenes" and e.whole and e.family ~= "writing")
			or string.find(want, " " .. e.id .. " ", 1, true)
			or (want == "small" and not e.whole)
			or (want == "writing" and e.family == "writing")
		then
			workspace:SetAttribute("SweepNow", e.id)
			rec = { t0 = os.clock(), sounds = {}, errs = {}, fx = 0, blank = 0 }
			local mine, ended = rec, false
			local ok, why = Booth.play(e.id, {
				onEnd = function()
					ended = true
				end,
			})
			mine.t0 = os.clock()
			if ok then
				local cap = e.length + 12
				if want == "small" then
					task.wait(math.min(e.length, 1))
				else
					while not ended and os.clock() - mine.t0 < cap do
						task.wait(0.1)
					end
				end
			end
			local ran = os.clock() - mine.t0
			rec = nil
			local s = {}
			for _, x in mine.sounds do
				table.insert(
					s,
					string.format(
						"%.1f:%s:%s:%.2f",
						math.max(0, x[1]),
						x[2],
						string.match(x[3], "%d+$") or "none",
						x[4]
					)
				)
			end
			local v = Instance.new("StringValue")
			v.Name = e.id
			v.Value = string.format(
				"%s|%s|len=%.1f|ran=%.1f|ended=%s|fx=%d|blank=%d|%s|ERR %s",
				tostring(ok),
				tostring(why),
				e.length,
				ran,
				tostring(ended),
				mine.fx,
				mine.blank,
				table.concat(s, " "),
				table.concat(mine.errs, " ## ")
			)
			v.Parent = out
			pcall(Booth.stop)
			task.wait(if want == "small" then 0.05 else 1.2)
		end
	end
	workspace:SetAttribute("SweepNow", "DONE")
	workspace:GetAttributeChangedSignal("SweepGo"):Wait()
end
