-- Zero-based tab shortcuts: cmd+0 goes to the first tab.
-- This takes cmd+0 from "Reset Font Size".
rex.bind("cmd+[Digit0]", "client.tab.goto", { index = 1 })
rex.bind("cmd+[Digit1]", "client.tab.goto", { index = 2 })
rex.bind("cmd+[Digit2]", "client.tab.goto", { index = 3 })
rex.bind("cmd+[Digit3]", "client.tab.goto", { index = 4 })
rex.bind("cmd+[Digit4]", "client.tab.goto", { index = 5 })
rex.bind("cmd+[Digit5]", "client.tab.goto", { index = 6 })
rex.bind("cmd+[Digit6]", "client.tab.goto", { index = 7 })
rex.bind("cmd+[Digit7]", "client.tab.goto", { index = 8 })
rex.bind("cmd+[Digit8]", "client.tab.goto", { index = 9 })
rex.bind("cmd+[Digit9]", "client.tab.goto", { index = 10 })

local TERMINAL = "com.superlogical.terminal"

-- Returns true if Neovim runs in the front of this pane.
local function runs_nvim(block_id)
  local p = rex.block.call(TERMINAL, "process", { block_id = block_id })
  return p ~= nil and p.foreground ~= nil and p.foreground.name == "nvim"
end

-- Move focus between splits with ctrl+arrows.
-- Neovim gets the key instead, and moves between its own splits first.
-- At its last split it runs `rex focus` to move on to the next pane.
for _, direction in ipairs{ "left", "right", "up", "down" } do
  rex.bind("ctrl+" .. direction, function(ctx, ev)
    if runs_nvim(ctx.block_id) then return false end
    rex.session.focus_direction{ direction = direction }
    return true
  end)
end

-- Swap splits with ctrl+shift+arrows.
rex.bind("ctrl+shift+left", "pane.move", { direction = "left" })
rex.bind("ctrl+shift+right", "pane.move", { direction = "right" })
rex.bind("ctrl+shift+up", "pane.move", { direction = "up" })
rex.bind("ctrl+shift+down", "pane.move", { direction = "down" })

-- Resize splits with ctrl+plus and ctrl+minus, ctrl+cmd+= makes them even.
-- Plus grows the focused pane, and minus shrinks it. Plus is the keypad plus key.
-- Neovim gets the key instead, and resizes its own splits first.
-- Without a split of its own it runs the `resize_pane` action to resize the pane.
local RESIZE_STEP = 0.05

-- Returns the first block of a layout.
local function first_block(node)
  while node.split ~= nil do node = node.split.before end
  return node.block_id
end

-- Returns the split that directly holds the block, the side the block is on,
-- and a block on the other side. Returns nil if no split holds the block.
local function find_split(node, block_id)
  if node == nil or node.split == nil then return nil end
  local s = node.split
  if s.before.block_id == block_id then return s, "before", first_block(s.after) end
  if s.after.block_id == block_id then return s, "after", first_block(s.before) end
  local split, side, other = find_split(s.before, block_id)
  if split ~= nil then return split, side, other end
  return find_split(s.after, block_id)
end

-- Grows the pane by this share of its split. A negative step shrinks it.
local function resize_pane(ctx, step)
  local view = rex.session.view{ session_id = ctx.session_id }
  for _, w in ipairs(view and view.windows or {}) do
    for _, l in ipairs(w.layers or {}) do
      local split, side, other = find_split(l.layout, ctx.block_id)
      if split ~= nil then
        local before = side == "before"
        local ratio = split.ratio + (before and step or -step)
        local _, err = rex.session.resize_pane{
          session_id      = ctx.session_id,
          direction       = split.direction,
          before_block_id = before and ctx.block_id or other,
          after_block_id  = before and other or ctx.block_id,
          ratio           = math.max(0.1, math.min(0.9, ratio)),
        }
        if err ~= nil then error(err, 0) end
        return
      end
    end
  end
end

rex.action{
  name    = "resize_pane",
  title   = "Grow or Shrink Pane",
  args    = { step = "number" },
  repeats = true,
  run     = function(ctx, args) resize_pane(ctx, args.step) end,
}

rex.action{
  name    = "resize_split",
  title   = "Grow or Shrink Pane or Neovim Split",
  args    = { grow = "boolean" },
  repeats = true,
  run     = function(ctx, args)
    if runs_nvim(ctx.block_id) then
      -- What a terminal sends for ctrl+plus and ctrl+minus.
      rex.block.call(TERMINAL, "write", {
        block_id = ctx.block_id,
        data     = args.grow and "\27[57413;5u" or "\27[45;5u",
      })
    else
      resize_pane(ctx, args.grow and RESIZE_STEP or -RESIZE_STEP)
    end
  end,
}
rex.bind("ctrl+[Minus]", "resize_split", { grow = false })
rex.bind("ctrl+[NumpadAdd]", "resize_split", { grow = true })
rex.bind("ctrl+cmd+[Equal]", "pane.balance")

-- Opens a new tab in the home directory, not in the directory of the current tab.
-- The tab runs the command, or a shell if there is none.
local function new_tab_home(ctx, command)
  local w, err = rex.session.new_window{
    layout = rex.layout.block{
      flavor  = "com.superlogical.terminal.shell",
      options = { cwd = os.getenv("HOME"), command = command },
    },
  }
  if err ~= nil then error(err, 0) end
  -- Give the app a moment to learn about the new tab, or it ignores the switch below.
  rex.exec{ "sleep", "0.05" }
  -- The app does not switch to a tab that the server created on its own.
  rex.client.queue("session.select", {
    session_id = ctx.session_id,
    window_id  = w.window_id,
  })
end

rex.action{
  name  = "new_tab_home",
  title = "New Tab in Home Directory",
  run   = function(ctx, args) new_tab_home(ctx) end,
}
rex.bind("cmd+t", "new_tab_home")

-- Open Claude in a new tab in the home directory.
-- The tab closes when Claude exits, as no shell runs behind it.
rex.action{
  name  = "new_tab_claude",
  title = "New Tab with Claude",
  run   = function(ctx, args) new_tab_home(ctx, { "claude" }) end,
}
rex.bind("cmd+shift+t", "new_tab_claude")

-- Open Claude in a split, in the same directory as the focused pane.
-- Like cmd+enter, it splits along the longer side: right of a wide pane, below a tall one.
-- Claude takes 30% of the space.
-- The command skips ~/.zshrc and its direnv hook, so load the .envrc here.
-- The share of the existing pane, so Claude gets 30%.
local CLAUDE_RATIO = 0.7

-- Returns the ratio of the split with this ID, or nil if it is gone.
local function split_ratio(session_id, split_id)
  local view = rex.session.view{ session_id = session_id }
  local function find(node)
    if node == nil or node.split == nil then return nil end
    if node.split.split_id == split_id then return node.split.ratio end
    return find(node.split.before) or find(node.split.after)
  end
  for _, w in ipairs(view and view.windows or {}) do
    for _, l in ipairs(w.layers or {}) do
      local r = find(l.layout)
      if r ~= nil then return r end
    end
  end
  return nil
end

rex.action{
  name  = "split_claude",
  title = "Split with Claude",
  run   = function(ctx, args)
    local p = rex.block.call("com.superlogical.terminal", "process", { block_id = ctx.block_id })
    local cwd = p and p.foreground and p.foreground.cwd or os.getenv("HOME")
    local s = rex.block.call("com.superlogical.terminal", "size", { block_id = ctx.block_id })
    local wide = s.columns * s.cell_width_px > s.rows * s.cell_height_px
    local direction = wide and "horizontal" or "vertical"
    local split, err = rex.session.new_split{
      session_id = ctx.session_id,
      anchor_id  = ctx.block_id,
      direction  = direction,
      side       = "after",
      ratio      = CLAUDE_RATIO,
      focus      = true,
      layout     = rex.layout.block{
        flavor  = "com.superlogical.terminal.shell",
        options = { cwd = cwd, command = { "direnv", "exec", cwd, "claude" } },
      },
    }
    if err ~= nil then error(err, 0) end
    -- The app resets a new split to 50/50 shortly after it is made.
    -- Watch for that for up to half a second, and resize as soon as it happens.
    for _ = 1, 25 do
      rex.exec{ "sleep", "0.02" }
      local ratio = split_ratio(ctx.session_id, split.split_ids[1])
      if ratio == nil then return end
      if math.abs(ratio - CLAUDE_RATIO) > 0.01 then
        local _, err = rex.session.resize_pane{
          session_id      = ctx.session_id,
          direction       = direction,
          before_block_id = ctx.block_id,
          after_block_id  = split.block_ids[1],
          ratio           = CLAUDE_RATIO,
        }
        if err ~= nil then error(err, 0) end
        return
      end
    end
  end,
}
rex.bind("cmd+shift+c", "split_claude")
