-- ChzzkDonation: 치지직 후원 → 팰월드 효과 모드 (UE4SS Lua)
-- 1단계(최소판): 게임 안에서 모드가 도는지만 확인한다.
--   - 1초마다 heartbeat.txt 에 현재 시각을 쓴다.
--   - 시작할 때 runtime-version.txt 에 프로토콜 버전을 쓴다.
-- 아직 command.txt 는 읽지 않는다. (효과 없음)

local MOD_NAME = "ChzzkDonation"
local PROTOCOL_VERSION = "1"
local HEARTBEAT_MS = 1000

local function log(msg)
    print(string.format("[%s] %s\n", MOD_NAME, msg))
end

-- 이 파일 위치(…/Mods/ChzzkDonation/Scripts/main.lua)에서 모드 폴더(…/Mods/ChzzkDonation)를 구한다.
local function find_mod_dir()
    local info = debug.getinfo(1, "S")
    local src = info and info.source or ""
    if src:sub(1, 1) == "@" then
        local scripts_dir = src:sub(2):match("^(.*)[/\\][^/\\]+$")
        local mod_dir = scripts_dir and scripts_dir:match("^(.*)[/\\][^/\\]+$")
        if mod_dir then
            return mod_dir
        end
    end
    -- 못 찾으면 게임 실행 폴더(Pal/Binaries/Win64) 기준 경로를 쓴다.
    return "ue4ss/Mods/" .. MOD_NAME
end

local MOD_DIR = find_mod_dir()

local function path(name)
    return MOD_DIR .. "/" .. name
end

-- 임시 파일에 쓴 뒤 이름을 바꿔서, 읽는 쪽이 반쯤 쓰인 파일을 보지 않게 한다.
local function write_file(name, text)
    local final_path = path(name)
    local tmp_path = final_path .. ".tmp"
    local f, err = io.open(tmp_path, "w")
    if not f then
        return false, err
    end
    f:write(text)
    f:close()
    os.remove(final_path)
    local ok, rename_err = os.rename(tmp_path, final_path)
    if not ok then
        return false, rename_err
    end
    return true
end

local ok, err = write_file("runtime-version.txt", PROTOCOL_VERSION .. "\n")
if ok then
    log("시작. 모드 폴더: " .. MOD_DIR .. " / 프로토콜 버전 " .. PROTOCOL_VERSION)
else
    log("runtime-version.txt 쓰기 실패: " .. tostring(err))
end

local heartbeat_failed = false
LoopAsync(HEARTBEAT_MS, function()
    local hb_ok, hb_err = write_file("heartbeat.txt", string.format("%d %s\n", os.time(), os.date("%Y-%m-%d %H:%M:%S")))
    if not hb_ok and not heartbeat_failed then
        heartbeat_failed = true -- 같은 오류를 1초마다 찍지 않는다.
        log("heartbeat.txt 쓰기 실패: " .. tostring(hb_err))
    elseif hb_ok then
        heartbeat_failed = false
    end
    return false -- false 를 돌려주면 계속 반복한다.
end)
