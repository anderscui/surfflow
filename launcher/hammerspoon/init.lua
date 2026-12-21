local M = {}
local context = nil

-- 测试输出：每次提交覆盖此文件，不放进 Git 仓库
local outputPath = hs.configdir .. "/surfflow-last-request.json"

-- 某些应用或控件不支持相应辅助功能属性
local function attribute(element, name)
    if not element then return nil end

    local ok, value = pcall(function()
        return element:attributeValue(name)
    end)

    if ok then return value end
    return nil
end

local function captureContext(useClipboard)
    -- 必须在显示输入框之前读取
    local app = hs.application.frontmostApplication()
    local window = hs.window.focusedWindow()
    local focused = attribute(
        hs.axuielement.systemWideElement(),
        "AXFocusedUIElement"
    )

    local text = attribute(focused, "AXSelectedText")
    -- local element = hs.uielement.focusedElement()
    -- local text = element and element:selectedText() or nil

    local source = "accessibility"

    -- 只有用户明确使用备用快捷键时，才读取剪贴板
    if useClipboard then
        text = hs.pasteboard.getContents()
        source = "clipboard"
    end

    if type(text) ~= "string" or text == "" then
        text = ""
        source = "unavailable"
    end

    return {
        captured_at = os.date("!%Y-%m-%dT%H:%M:%SZ"),
        app_name = app and app:name() or "",
        bundle_id = app and app:bundleID() or "",
        pid = app and app:pid() or 0,
        window_id = window and window:id() or 0,
        window_title = window and window:title() or "",
        focused_role = attribute(focused, "AXRole") or "",
        text = text,
        text_source = source,
    }
end

M.chooser = hs.chooser.new(function(choice)
    local captured = context
    context = nil

    -- Esc 取消时不提交
    if not choice or not captured then return end

    local request = {
        input = choice.input,
        context = captured,
    }

    -- 未来在这里替换为调用 SurfFlow API
    local ok, result = pcall(function()
        return hs.json.write(request, outputPath, true, true)
    end)

    if ok and result then
        hs.alert.show("已保存 SurfFlow 请求")
    else
        hs.alert.show("保存失败，请检查 Hammerspoon Console")
        print("SurfFlow JSON write failed: " .. tostring(result))
    end
end)

local function refreshChoices(query)
    if not context then return end

    query = query or ""
    local hasInput = query:match("%S") ~= nil
    local detail

    if context.text_source == "unavailable" then
        detail = "未读取到选中文本；仍可直接输入任务"
    else
        detail = "已读取文本，来源：" .. context.text_source
    end

    M.chooser:choices({
        {
            text = hasInput and ("提交：" .. query) or "请输入任务",
            subText = context.app_name .. " · " .. detail,
            input = query,
            valid = hasInput,
        },
    })
end

M.chooser:placeholderText("输入任务，例如：翻译选中文本")
M.chooser:width(55)
M.chooser:rows(3)
M.chooser:queryChangedCallback(refreshChoices)

local function launch(useClipboard)
    -- 避免输入框打开后再次触发，覆盖原应用信息
    if M.chooser:isVisible() then return end

    context = captureContext(useClipboard)
    M.chooser:query("")
    refreshChoices("")
    M.chooser:show()
end

-- 正常模式：自动读取选中文本
M.normalHotkey = hs.hotkey.bind(
    {"ctrl", "alt"}, "space",
    function() launch(false) end
)

-- 备用模式：先自行 Cmd+C，再使用此快捷键
M.clipboardHotkey = hs.hotkey.bind(
    {"ctrl", "alt", "shift"}, "space",
    function() launch(true) end
)

return M
