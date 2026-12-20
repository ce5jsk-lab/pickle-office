-- Run from PathOfBuilding-PoE2/src as cwd:
--   ~/workspace/pob/tools/luajit/bin/luajit ../../probe.lua <xml path> [quality]
local xmlPathArg = arg and arg[1]
package.path = package.path .. ";/home/hatch/workspace/pob/tools/lua/?.lua"
-- A few entry files start with a "#@ SimpleGraphic" marker LuaJIT can't parse.
-- Override dofile/loadfile to strip a leading "#..." line.
local orig_dofile, orig_loadfile = dofile, loadfile
local function stripLoad(path)
  local fh = io.open(path, "r")
  if not fh then return nil end
  local src = fh:read("*a"); fh:close()
  if src:sub(1,1) == "#" then src = src:gsub("^#[^\n]*\n", "", 1) end
  return loadstring(src, "@"..path)
end
function loadfile(path, ...)
  if path and path:sub(-4) == ".lua" then
    local fn = stripLoad(path)
    if fn then return fn end
  end
  return orig_loadfile(path, ...)
end
function dofile(path)
  local fn = path and stripLoad(path)
  if fn then return fn() end
  return orig_dofile(path)
end
dofile("HeadlessWrapper.lua")

local xmlPath = xmlPathArg
local f = assert(io.open(xmlPath, "r"))
local xml = f:read("*a"); f:close()

loadBuildFromXML(xml, "probe")
runCallback("OnFrame")

local out = build.calcsTab.mainOutput
local keys = {"AverageDamage","TotalDPS","CombinedDPS","Speed","PowerCharges","PowerChargesMax",
  "ProjectileCount","Projectiles","ManaCost"}
for _,k in ipairs(keys) do print(k, tostring(out[k])) end

-- dump any output keys mentioning projectile / charge / hit
local ks = {}
for k,v in pairs(out) do
  if type(k)=="string" and (k:lower():find("projectile") or k:lower():find("charge")) then
    ks[#ks+1]=k.."="..tostring(v)
  end
end
table.sort(ks)
for _,s in ipairs(ks) do print("KEY", s) end

local env = build.calcsTab.mainEnv
for _,k in ipairs({"PhysicalMin","PhysicalMax","FireMin","FireMax","ColdMin","ColdMax","LightningMin","LightningMax","ChaosMin","ChaosMax","AverageHit","HitChance","CritChance"}) do
  print("DMG", k, tostring(out[k]))
end
local dk={}
for k,v in pairs(out) do if type(k)=="string" and type(v)=="number" and (k:find("Damage") or k:find("Hit")) then dk[#dk+1]=k.."="..v end end
table.sort(dk); for _,s in ipairs(dk) do print("DKEY",s) end
print("skillPart", tostring(env and env.player and env.player.mainSkill and env.player.mainSkill.skillPart),
      tostring(env and env.player and env.player.mainSkill and env.player.mainSkill.skillPartName))

local grp = build.skillsTab.socketGroupList[build.mainSocketGroup]
print("mainSocketGroup", build.mainSocketGroup, grp and grp.label)
if grp then
  for i,g in ipairs(grp.gemList) do
    print("GEM", i, g.nameSpec, "lvl", g.level, "q", g.quality, "statSet", g.statSet and g.statSet.index, "statSetCalcs", g.statSetCalcs and g.statSetCalcs.index)
  end
  local ae = grp.displaySkillList and grp.displaySkillList[1]
  if ae then
    print("displaySkill statSet", ae.statSet and ae.statSet.label, ae.statSetIndex)
    if ae.grantedEffect then
      for i,ss in ipairs(ae.grantedEffect.statSets) do print("STATSET", i, ss.label) end
    end
  end
end

-- main skill info
if env and env.player and env.player.mainSkill then
  local ms = env.player.mainSkill
  print("mainSkill name", ms.activeEffect and ms.activeEffect.grantedEffect and ms.activeEffect.grantedEffect.name)
  if ms.skillCfg then
    for k,v in pairs(ms.skillCfg) do print("skillCfg", k, tostring(v)) end
  end
end
