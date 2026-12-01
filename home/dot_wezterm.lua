local wezterm = require 'wezterm'

local act = wezterm.action
local function launch(command)
    return act.SpawnCommandInNewTab {
        -- A login interactive shell activates mise/uv/rustup PATH consistently.
        args = { "/bin/zsh", "-lic", "exec " .. command },
        domain = "CurrentPaneDomain",
    }
end
local project_picker = wezterm.action_callback(function(window, pane)
    local ok, output, err = wezterm.run_child_process {
        wezterm.home_dir .. "/.local/bin/project-list",
    }
    if not ok then
        window:toast_notification("Projects", err, nil, 5000)
        return
    end
    local parsed, choices = pcall(wezterm.json_parse, output)
    if not parsed then
        window:toast_notification("Projects", "Could not read project list", nil, 5000)
        return
    end
    window:perform_action(act.InputSelector {
        title = "Project or Git worktree", fuzzy = true, choices = choices,
        action = wezterm.action_callback(function(win, target, id)
            if id then
                win:perform_action(act.SwitchToWorkspace {
                    name = id,
                    spawn = { cwd = id, domain = "CurrentPaneDomain" },
                }, target)
            end
        end),
    }, pane)
end)

local config = {
    automatically_reload_config = true,
    font = wezterm.font "FiraCode Nerd Font",
    font_size = 10.0,
    harfbuzz_features = { "calt=0", "clig=0", "liga=0" },  -- Disable ligatures
    freetype_load_target = "HorizontalLcd",
    color_scheme = 'Github Light (Gogh)',

    colors = {
        foreground = "#24292e",
        background = "#ffffff",
        cursor_bg = "#24292e",
        cursor_border = "#24292e",
        cursor_fg = "#ffffff",
        selection_bg = "#e1e4e8",
        selection_fg = "#24292e",
        ansi = {
            "#24292e", -- black
            "#d73a49", -- red
            "#28a745", -- green
            "#d79b00", -- yellow (adjusted from #ffcc00 to be more readable)
            "#0366d6", -- blue
            "#6f42c1", -- magenta
            "#22863a", -- cyan
            "#586069", -- white
        },
        brights = {
            "#959da5", -- bright black
            "#f97583", -- bright red
            "#34d058", -- bright green
            "#f1af5f", -- bright yellow (adjusted for readability)
            "#2188ff", -- bright blue
            "#8a63d2", -- bright magenta
            "#85e89d", -- bright cyan
            "#6a737d", -- bright white
        },
    },
    enable_tab_bar = false,
    window_decorations = "RESIZE",
    native_macos_fullscreen_mode = true,
    hide_tab_bar_if_only_one_tab = true,
    unix_domains = { { name = "local-dev" } },
    default_gui_startup_args = { "connect", "local-dev" },
    audible_bell = "Disabled",
    visual_bell = {
        fade_in_function = "EaseIn",
        fade_in_duration_ms = 0,
        fade_out_function = "EaseOut",
        fade_out_duration_ms = 0,
    },
    leader = { key="a", mods="CTRL" },
    keys = {
        { key = "a", mods = "LEADER", action = act.SendKey { key = "a", mods = "CTRL" } },
        { key = "p", mods = "LEADER", action = project_picker },
        { key = "w", mods = "LEADER", action = act.ShowLauncherArgs { flags = "FUZZY|WORKSPACES" } },
        { key = "e", mods = "LEADER", action = launch("nvim") },
        { key = "c", mods = "LEADER", action = launch("claude") },
        { key = "x", mods = "LEADER", action = launch("codex") },
        { key = "D", mods = "LEADER", action = act.DetachDomain "CurrentPaneDomain" },
        { key = "-", mods = "LEADER",       action=wezterm.action{SplitVertical={domain="CurrentPaneDomain"}}},
        { key = "|",mods = "LEADER",       action=wezterm.action{SplitHorizontal={domain="CurrentPaneDomain"}}},
        { key = "z", mods = "LEADER",       action="TogglePaneZoomState" },
        { key = "h", mods = "LEADER",       action=wezterm.action{ActivatePaneDirection="Left"}},
        { key = "j", mods = "LEADER",       action=wezterm.action{ActivatePaneDirection="Down"}},
        { key = "k", mods = "LEADER",       action=wezterm.action{ActivatePaneDirection="Up"}},
        { key = "l", mods = "LEADER",       action=wezterm.action{ActivatePaneDirection="Right"}},
        { key = 't', mods = 'CMD', action = wezterm.action{SpawnTab="CurrentPaneDomain"} },
        { key = 'w', mods = 'CMD', action = wezterm.action{CloseCurrentTab={confirm=true}} },
        { key = 'LeftArrow', mods = 'CMD|SHIFT', action = wezterm.action.ActivateTabRelative(-1) },
        { key = 'RightArrow', mods = 'CMD|SHIFT', action = wezterm.action.ActivateTabRelative(1) },
        { key = "LeftArrow", mods = "LEADER",       action=wezterm.action{ActivatePaneDirection="Left"}},
        { key = "RightArrow", mods = "LEADER",       action=wezterm.action{ActivatePaneDirection="Right"}},

    },
}

return config
