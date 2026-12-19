-- NOT Studio-tested. Run in neutral pose.
-- ModuleScript. Pass an unscaled neutral R6 mannequin. No joint edits.
local R = {}
local defs = {
	Head = { Vector3.new(2, 1, 1), Vector3.new(0, 1.5, 0) },
	Torso = { Vector3.new(2, 2, 1), Vector3.zero },
	HumanoidRootPart = { Vector3.new(2, 2, 1), Vector3.zero },
}
for sign, side in pairs({ [-1] = "Left", [1] = "Right" }) do
	defs[side .. " Arm"] = { Vector3.new(1, 2, 1), Vector3.new(sign * 1.5, 0, 0) }
	defs[side .. " Leg"] = { Vector3.new(1, 2, 1), Vector3.new(sign * 0.5, -2, 0) }
end
function R.inspect(model, tol)
	tol = tol or 0.025
	local h = model:FindFirstChildOfClass("Humanoid")
	local torso = model:FindFirstChild("Torso")
	local issues = {}
	if not h or h.RigType ~= Enum.HumanoidRigType.R6 then
		table.insert(issues, "Check rig type")
	end
	for name, desc in pairs(defs) do
		local p = model:FindFirstChild(name)
		if not p or not p:IsA("BasePart") then
			table.insert(issues, name .. " missing")
		else
			if (p.Size - desc[1]).Magnitude > tol then
				table.insert(issues, name .. " variant size " .. tostring(p.Size))
			end
			if torso and torso:IsA("BasePart") then
				local pos = torso.CFrame:PointToObjectSpace(p.Position)
				if (pos - desc[2]).Magnitude > tol then
					table.insert(issues, name .. " variant rest position " .. tostring(pos))
				end
			end
		end
	end
    local expected={Head="Torso",Torso="HumanoidRootPart",["Left Arm"]="Torso",["Right Arm"]="Torso",["Left Leg"]="Torso",["Right Leg"]="Torso"}
    local seen={}
    for _,j in model:GetDescendants() do
        if j:IsA("Motor6D") then
            local a,b=j.Part0,j.Part1
            if a and b and expected[b.Name] then
                if seen[b.Name] or a~=model:FindFirstChild(expected[b.Name]) or b~=model:FindFirstChild(b.Name) then
                    table.insert(issues,"wrong or repeated parent "..b.Name)
                end
                local gap=(a.CFrame*j.C0):ToObjectSpace(b.CFrame*j.C1)
                local _,angle=gap:ToAxisAngle()
                if gap.Position.Magnitude>tol or math.abs(angle)>.01 then table.insert(issues,"bind gap "..b.Name) end
                seen[b.Name]=true
            end
        end
    end
    for name in expected do if not seen[name] then table.insert(issues,"missing joint "..name) end end
    return issues
end
function R.attach(limb, template, offset, name)
	assert(limb:IsA("BasePart") and template:IsA("BasePart"))
	assert(not limb:FindFirstChild(name), "Duplicate cosmetic")
	local p = template:Clone()
	assert(p, "Template must be archivable")
	p.Name = name
	p.Anchored = false
	p.Massless = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CFrame = limb.CFrame * offset
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = limb
	weld.Part1 = p
	weld.Parent = p
	p.Parent = limb
	return p
end
return R
