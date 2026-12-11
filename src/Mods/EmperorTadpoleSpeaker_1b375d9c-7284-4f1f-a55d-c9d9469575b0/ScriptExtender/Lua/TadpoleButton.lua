-- Tadpole button only for Tavs who took a tadpole.
--
-- When the first tadpole is eaten, the game turns the tadpole button on for
-- everyone who accepted the powers and gives them Illithid Persuasion for free.
-- This sets the button back to its "no tadpole" state (SetTadpoleTreeState 0)
-- on Tavs who never took one, and puts back the game's own state as soon as
-- they do. Origin companions are not changed. Tags are never touched, so the
-- ILLITHID tag that Moonrise Towers and other places check stays.
--
-- A character counts as having taken a tadpole when any of these is true:
--   * GLO_Tadpole_Event_FirstConsumed is set on them (they ate one from a jar)
--   * they picked a power in the tree themselves (TADPOLE_ASSIGNED)
--   * they used the astral tadpole (PARTIAL_CEREMORPH)
--   * they have more than the one free power
--   * this mod saw the game give them a tadpole point (PersistentVars)
--
-- Console (Script Extender, server context):
--   !tadpolebutton show   count the selected character as having taken one
--   !tadpolebutton hide   hide it on the selected character no matter what
--   !tadpolebutton list   print every party member and their state

local FIRST_CONSUMED = "GLO_Tadpole_Event_FirstConsumed_fab5ae97-23b5-4bf2-88ae-0b1bd57523d8"
local TADPOLE_ASSIGNED = "TADPOLE_ASSIGNED_089d4ca5-2cf0-4f54-84d9-1fdea055c93f"
local PARTIAL_CEREMORPH = "PARTIAL_CEREMORPH_c0cd4ed8-11d1-4fb1-ae3a-3a14e41267c8"
local ILLITHID = "ILLITHID_1eec74e8-3673-4500-abec-57b7ed8469ed"

local function log(msg)
    Ext.Utils.Print("[EmperorTadpoleSpeaker] " .. msg)
end

local function key(char)
    local s = tostring(char)
    return string.sub(s, -36)
end

local function vars()
    PersistentVars = PersistentVars or {}
    PersistentVars.TookTadpole = PersistentVars.TookTadpole or {}
    PersistentVars.Ignored = PersistentVars.Ignored or {}
    PersistentVars.Restored = PersistentVars.Restored or {}
    return PersistentVars
end

local function rows(db, ...)
    local ok, result = pcall(function(...) return db:Get(...) end, ...)
    if ok and result then return result end
    return {}
end

local function players()
    local list = {}
    for _, row in ipairs(rows(Osi.DB_Players, nil)) do list[#list + 1] = row[1] end
    return list
end

local function safe(fn, ...)
    local ok, result = pcall(fn, ...)
    if ok then return result end
    return nil
end

local function tookTadpole(char)
    local v = vars()
    local k = key(char)
    if v.TookTadpole[k] then return true end
    if v.Ignored[k] then return false end
    if safe(Osi.GetFlag, FIRST_CONSUMED, char) == 1 then return true end
    if safe(Osi.IsTagged, char, TADPOLE_ASSIGNED) == 1 then return true end
    if safe(Osi.IsTagged, char, PARTIAL_CEREMORPH) == 1 then return true end
    local count = safe(Osi.GetTadpolePowersCount, char)
    if type(count) == "number" and count > 1 then return true end
    return false
end

-- The state the game itself would give this character, from GLO_Tadpole_PostEA.
local function gameState(char)
    if safe(Osi.IsTagged, char, ILLITHID) ~= 1 then return 0 end
    if #rows(Osi.DB_GLO_TadpoleTreeEnabled, 1) == 0 then return 0 end
    if #rows(Osi.DB_GLO_DaisyAccepted, char) > 0 then return 2 end
    return 1
end

-- Only characters you made yourself (Tav, Dark Urge, other players' Tavs,
-- hirelings). The 10 origin companions are left to the game.
local function isTav(char)
    return #rows(Osi.DB_Origins, char) == 0
end

local function apply(char)
    if char == nil then return end
    local v = vars()
    local k = key(char)
    if v.Ignored[k] then
        pcall(Osi.SetTadpoleTreeState, char, 0)
    elseif isTav(char) then
        local state = tookTadpole(char) and gameState(char) or 0
        pcall(Osi.SetTadpoleTreeState, char, state)
    elseif not v.Restored[k] then
        -- Version 1.1.0 also changed companions. Give each one the game's own
        -- state back once, then leave them alone.
        v.Restored[k] = true
        pcall(Osi.SetTadpoleTreeState, char, gameState(char))
    end
end

local function applyAll()
    for _, char in ipairs(players()) do apply(char) end
end

-- The game sets the button again in its own rules, so run once right away
-- and once a moment later, after those rules are done.
local function refresh(char)
    if char then apply(char) else applyAll() end
    Ext.Timer.WaitFor(300, function()
        if char then apply(char) else applyAll() end
    end)
end

local function markTook(char, why)
    local v = vars()
    local k = key(char)
    v.Ignored[k] = nil
    v.Restored[k] = nil
    if not v.TookTadpole[k] then
        v.TookTadpole[k] = true
        log(tostring(char) .. " took a tadpole (" .. why .. "), showing the button")
    end
    refresh(char)
end

-- Every way the game hands out a tadpole point goes through this PROC.
Ext.Osiris.RegisterListener("PROC_AddTadpolePoint", 1, "after", function(char)
    markTook(char, "tadpole point")
end)

Ext.Osiris.RegisterListener("TadpolePowerAssigned", 2, "after", function(char, _)
    markTook(char, "picked a power")
end)

Ext.Osiris.RegisterListener("FlagSet", 3, "after", function(flag, char, _)
    if string.find(tostring(flag), "fab5ae97-23b5-4bf2-88ae-0b1bd57523d8", 1, true) then
        markTook(char, "ate a tadpole")
    end
end)

Ext.Osiris.RegisterListener("TagSet", 2, "after", function(char, tag)
    local t = tostring(tag)
    if string.find(t, "c0cd4ed8-11d1-4fb1-ae3a-3a14e41267c8", 1, true) then
        markTook(char, "astral tadpole")
    elseif string.find(t, "1eec74e8-3673-4500-abec-57b7ed8469ed", 1, true) then
        refresh(char)
    end
end)

-- Places where the game sets the button itself.
for _, db in ipairs({ "DB_Tadpole_Activated", "DB_GLO_TadpoleTreeEnabledForPlayer", "DB_GLO_DaisyAccepted" }) do
    Ext.Osiris.RegisterListener(db, 1, "after", function(char) refresh(char) end)
end
for _, db in ipairs({ "DB_GLO_TadpoleTreeEnabled", "DB_Tadpole_AllowUIEvents" }) do
    Ext.Osiris.RegisterListener(db, 1, "after", function(_) refresh(nil) end)
end
Ext.Osiris.RegisterListener("LevelGameplayStarted", 2, "after", function(_, _) refresh(nil) end)
Ext.Osiris.RegisterListener("CharacterJoinedParty", 1, "after", function(char) refresh(char) end)

Ext.RegisterConsoleCommand("tadpolebutton", function(_, action)
    local char = Osi.GetHostCharacter()
    local v = vars()
    if action == "show" then
        markTook(char, "console")
    elseif action == "hide" then
        v.TookTadpole[key(char)] = nil
        v.Ignored[key(char)] = true
        refresh(char)
        log(tostring(char) .. " no longer counted by the mod")
    else
        for _, c in ipairs(players()) do
            log(string.format("%s tav=%s took=%s game=%d", tostring(c), tostring(isTav(c)), tostring(tookTadpole(c)), gameState(c)))
        end
    end
end)
