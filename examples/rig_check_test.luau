local roblox=require("@lune/roblox")
local Vector3,CFrame,Instance=roblox.Vector3,roblox.CFrame,roblox.Instance
local luau=require("@lune/luau")
local fs=require("@lune/fs")
local source=fs.readFile("examples/RigCheck.luau")
local R=luau.load(source,{environment={Vector3=Vector3,Enum=roblox.Enum}})()
local model=Instance.new("Model")
local h=Instance.new("Humanoid")
h.RigType=roblox.Enum.HumanoidRigType.R6
h.Parent=model
local function part(n,w,t,x,y)
    local p=Instance.new("Part")
    p.Name=n
    p.Size=Vector3.new(w,t,1)
    p.CFrame=CFrame.new(x,y,0)
    p.Position=p.CFrame.Position
    p.Parent=model
    return p
end
local function join(a,b)
    local m=Instance.new("Motor6D")
    m.Part0=a m.Part1=b m.C0=a.CFrame:ToObjectSpace(b.CFrame) m.C1=CFrame.identity m.Parent=a
    return m
end
local t=part("Torso",2,2,0,0)
join(part("HumanoidRootPart",2,2,0,0),t)
local head=part("Head",2,1,0,1.5)
local neck=join(t,head)
for i,s in {[-1]="Left",[1]="Right"} do
    join(t,part(s.." Arm",1,2,i*1.5,0))
    join(t,part(s.." Leg",1,2,i*.5,-2))
end
local issues=R.inspect(model)
assert(#issues==0,table.concat(issues,","))
head.Size=Vector3.new(1.2,1.2,1.2)
assert(#R.inspect(model)>0)
head.Size=Vector3.new(2,1,1)
neck.C0=CFrame.new(0,2,0)
assert(#R.inspect(model)>0)
neck:Destroy()
assert(#R.inspect(model)>0)
print("PASS six joints, wrong head, bad pivot and absent neck")
