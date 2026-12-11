-- Emperor Tadpole Speaker
--
-- After the Orpheus fight the Emperor offers you the astral tadpole
-- (dialog INT_EmperorRevealed_AfterOrpheus). If the character talking to him
-- has the TADPOLE_ASSIGNED tag, the only way to say no is a Wisdom roll.
-- Without the tag they get "Actually, I'd rather not" and the stomp option.
-- The game puts that tag only on a character who unlocked an illithid power.
--
-- When the scene starts on its own, vanilla just takes the first entry in
-- DB_Players. This mod starts it first with a better pick:
--   1. your own character (avatar) without the tag
--   2. any other party member without the tag
-- If nobody fits or the dialog can't start, vanilla does what it always does.
--
-- Clicking on the Emperor yourself isn't touched, the clicked character talks.

local DIALOG = "INT_EmperorRevealed_AfterOrpheus_b66e7115-ecea-7fc0-5a33-61a6eed77ab2"
local EMPEROR = "S_GLO_Emperor_73d49dc5-8b8b-45dc-a98c-927bb4e3169b"
local TADPOLE_ASSIGNED = "TADPOLE_ASSIGNED_089d4ca5-2cf0-4f54-84d9-1fdea055c93f"
local SCENE = "INT_AfterOrpheus"
local REZ_AD = "4ece64d9-4a77-0af8-8738-b43974520652" -- INT_EmperorRevealed_AD_EmperorRezzesAvatar

local function log(msg)
    Ext.Utils.Print("[EmperorTadpoleSpeaker] " .. msg)
end

local function rows(db)
    local ok, result = pcall(function() return db:Get(nil) end)
    if ok and result then return result end
    return {}
end

local function hasTag(char)
    return Osi.IsTagged(char, TADPOLE_ASSIGNED) == 1
end

local function candidates()
    local list, seen = {}, {}
    local avatars = {}
    for _, row in ipairs(rows(Osi.DB_Avatars)) do avatars[row[1]] = true end

    for _, row in ipairs(rows(Osi.DB_Players)) do
        local char = row[1]
        if avatars[char] and not hasTag(char) and not seen[char] then
            list[#list + 1] = char
            seen[char] = true
        end
    end
    for _, row in ipairs(rows(Osi.DB_Players)) do
        local char = row[1]
        if not hasTag(char) and not seen[char] then
            list[#list + 1] = char
            seen[char] = true
        end
    end
    return list
end

-- Starts the scene with the best speaker. Returns the speaker or nil.
local function startWithCleanSpeaker()
    for _, char in ipairs(candidates()) do
        local ok, started = pcall(Osi.QRY_StartDialog, DIALOG, EMPEROR, char)
        if ok and started then
            Osi.DB_SceneManager(char, SCENE)
            log("started the astral tadpole scene with " .. tostring(char))
            return char
        end
    end
    log("no free speaker without TADPOLE_ASSIGNED, leaving it to the game")
    return nil
end

local function onlyOnceSet(key)
    local ok, result = pcall(function() return Osi.DB_OnlyOnce:Get(key) end)
    return ok and result ~= nil and #result > 0
end

-- Orpheus subdued during gameplay. The vanilla rule tries every player in
-- order and stops once the Emperor is busy, so starting first wins.
Ext.Osiris.RegisterListener("PROC_INT_OrpheusSubduedInGameplay", 0, "before", function()
    startWithCleanSpeaker()
end)

-- The Emperor brought someone back and his short line ended (or failed).
local function afterRezAD(dialog, onceKey)
    if not string.find(tostring(dialog), REZ_AD, 1, true) then return end
    if onlyOnceSet(onceKey) then return end
    if startWithCleanSpeaker() then
        Osi.DB_OnlyOnce(onceKey)
    end
end

Ext.Osiris.RegisterListener("AutomatedDialogEnded", 2, "before", function(dialog, _)
    afterRezAD(dialog, "INT_PlayAfterOrpheus_AfterAD")
end)

Ext.Osiris.RegisterListener("AutomatedDialogRequestFailed", 2, "before", function(dialog, _)
    afterRezAD(dialog, "INT_PlayAfterOrpheus_AfterADFailed")
end)

Ext.Require("TadpoleButton.lua")

log("loaded")
