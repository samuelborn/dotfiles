vim.g.mapleader = ' '

vim.opt.expandtab = true
vim.opt.tabstop = 4
vim.opt.shiftwidth = 4

vim.opt.ignorecase = true
vim.opt.smartcase = true

vim.opt.number = true
vim.opt.signcolumn = 'no'
vim.opt.showmode = false
vim.opt.fillchars:append({ diff = " ", eob = " ", fold = " " })

vim.opt.scrolloff = 8
vim.opt.sidescrolloff = 4

vim.opt.wrap = false
vim.opt.linebreak = true
vim.opt.breakindent = true

vim.opt.splitright = true
vim.opt.splitbelow = true

vim.opt.undofile = true
vim.opt.shada = "!,'2000,<50,s10,h,r/tmp/,r/private/"
vim.opt.updatetime = 250
vim.opt.spelllang = "en,de"

vim.pack.add({
    { src = "https://github.com/catppuccin/nvim",                name = "catppuccin" },
    { src = "https://github.com/folke/snacks.nvim" },
    { src = "https://github.com/nvim-lualine/lualine.nvim" },
    { src = "https://github.com/nvim-mini/mini.files" },
    { src = "https://github.com/nvim-mini/mini.surround" },
    { src = "https://github.com/rafamadriz/friendly-snippets" },
    { src = "https://github.com/saghen/blink.cmp" },
    { src = "https://github.com/saghen/blink.lib" },
    { src = "https://github.com/stevearc/conform.nvim" },
    { src = 'https://github.com/dlyongemallo/diffview-plus.nvim' },
    { src = 'https://github.com/neovim/nvim-lspconfig' },
    { src = "https://github.com/nvim-treesitter/nvim-treesitter", version = "main" },
})

require("catppuccin").setup({
    color_overrides = {
        mocha = {
            base = "#141419",
            mantle = "#0f0f13",
            crust = "#0a0a0d",
            surface0 = "#2c2c30",
            surface1 = "#414146",
            surface2 = "#55555b",
        },
    },
})
vim.cmd.colorscheme("catppuccin-mocha")

vim.lsp.enable({ 'clangd', 'lua_ls', 'ruff', 'rust_analyzer', 'ty' })

require("nvim-treesitter").install({
    "bash", "cpp", "diff", "gitcommit", "html", "json", "json5", "make", "nix", "python",
    "rst", "rust", "starlark", "toml", "typst", "yaml", "zsh",
})
vim.api.nvim_create_autocmd("FileType", { callback = function(event) pcall(vim.treesitter.start, event.buf) end })

vim.keymap.set("n", "<C-s>", "<cmd>wa<cr>")
vim.keymap.set("n", "<C-d>", "<cmd>q<cr>")
vim.keymap.set("n", "<C-l>", "<cmd>qa<cr>")
vim.keymap.set("n", "<leader>W", "<cmd>w !sudo tee % > /dev/null<cr>")

vim.keymap.set({ "n", "x" }, "<leader>y", '"+y')
vim.keymap.set("n", "<leader>Y", '"+y$')
vim.keymap.set("n", "<A-y>", '<cmd>%y+<cr>')

vim.keymap.set("n", "ce", "cw")
vim.keymap.set("n", "gC", "yygccP", { remap = true })
vim.keymap.set("x", "gC", "ygvgcP", { remap = true })
vim.keymap.set("x", "<leader>rp", '"zy:%s/<C-r>z//g<left><left>')
vim.keymap.set("n", "<leader>L", "gg=G<C-o>")

vim.keymap.set("n", "<Esc>", "<cmd>nohlsearch<cr>")
vim.keymap.set("n", "*", "*zz")
vim.keymap.set("n", "#", "#zz")
vim.keymap.set("n", "<C-a>", "<C-u>zz")
vim.keymap.set("n", "<C-'>", "<C-d>zz")

vim.keymap.set("n", "<leader>d", vim.diagnostic.open_float)
vim.keymap.set("n", "<leader>i", function() vim.lsp.inlay_hint.enable(not vim.lsp.inlay_hint.is_enabled()) end)

vim.keymap.set("n", "<leader>cl", function() vim.fn.setreg("+", vim.fn.expand("%:.") .. ":" .. vim.fn.line(".")) end)
vim.keymap.set("n", "<leader>cL", function() vim.fn.setreg("+", vim.fn.expand("%:p") .. ":" .. vim.fn.line(".")) end)
vim.keymap.set("n", "<leader>cp", function() vim.fn.setreg("+", vim.fn.expand("%:.")) end)
vim.keymap.set("n", "<leader>cP", function() vim.fn.setreg("+", vim.fn.expand("%:p")) end)
vim.keymap.set("n", "<leader>cr", function() vim.fn.setreg("+", "`" .. vim.trim(vim.fn.getline(".")) .. "` (" .. vim.fn.expand("%:.") .. ":" .. vim.fn.line(".") .. ")") end)
vim.keymap.set("n", "<leader>cR", function() vim.fn.setreg("+", "`" .. vim.trim(vim.fn.getline(".")) .. "` (" .. vim.fn.expand("%:p") .. ":" .. vim.fn.line(".") .. ")") end)

-- Ctrl-arrows move between splits. At the last split they move on to the next Rex pane.
-- Ctrl-plus grows the current split, and Ctrl-minus shrinks it. Without a split they resize the Rex pane.
local function rex(...)
    if vim.env.REX_BIN_DIR then vim.system({ vim.env.REX_BIN_DIR .. "/rex", ... }) end
end

-- Returns "row" or "col" for the layout that directly holds the window, or nil if the window is alone.
local function parent_layout(win, node, parent)
    node = node or vim.fn.winlayout()
    if node[1] == "leaf" then return node[2] == win and parent or nil end
    for _, child in ipairs(node[2]) do
        local found = parent_layout(win, child, node[1])
        if found then return found end
    end
end

local modes = { "n", "i", "x", "t" }
for key, dir in pairs({ Left = { "h", "left" }, Down = { "j", "down" }, Up = { "k", "up" }, Right = { "l", "right" } }) do
    vim.keymap.set(modes, "<C-" .. key .. ">", function()
        local win = vim.api.nvim_get_current_win()
        vim.cmd.wincmd(dir[1])
        if vim.api.nvim_get_current_win() == win then rex("focus", dir[2]) end
    end)
end
for key, sign in pairs({ kPlus = "+", ["-"] = "-" }) do
    vim.keymap.set(modes, "<C-" .. key .. ">", function()
        local layout = parent_layout(vim.api.nvim_get_current_win())
        if layout == "row" then
            vim.cmd("vertical resize " .. sign .. "5")
        elseif layout == "col" then
            vim.cmd("resize " .. sign .. "5")
        else
            rex("do", "resize_pane", "step=" .. tonumber(sign .. "0.05"))
        end
    end)
end

-- Up/Down move by screen line in wrapped text; with a count they still move by real lines
vim.keymap.set({ "n", "x" }, "<Up>", "v:count ? 'k' : 'gk'", { expr = true })
vim.keymap.set({ "n", "x" }, "<Down>", "v:count ? 'j' : 'gj'", { expr = true })
vim.keymap.set("i", "<Up>", "<Cmd>normal! gk<CR>")
vim.keymap.set("i", "<Down>", "<Cmd>normal! gj<CR>")

-- Alt-arrows jump by word, like in other macOS text fields
vim.keymap.set({ "n", "x" }, "<M-Left>", "b")
vim.keymap.set({ "n", "x" }, "<M-Right>", "w")
vim.keymap.set({ "i", "c" }, "<M-Left>", "<S-Left>")
vim.keymap.set({ "i", "c" }, "<M-Right>", "<S-Right>")

require("snacks").setup({
    picker = { enabled = true },
    notifier = { enabled = true }
})
vim.keymap.set("n", "<leader><leader>", Snacks.picker.smart)
vim.keymap.set("n", "<leader>sb", Snacks.picker.buffers)
vim.keymap.set("n", "<leader>sf", Snacks.picker.files)
vim.keymap.set("n", "<leader>sg", Snacks.picker.grep)
vim.keymap.set("n", "<leader>sh", Snacks.picker.help)
vim.keymap.set("n", "<leader>sr", Snacks.picker.resume)
vim.keymap.set("n", "<leader>E", Snacks.explorer.open)
vim.keymap.set("n", "gd", Snacks.picker.lsp_definitions)
vim.keymap.set("n", "gr", Snacks.picker.lsp_references, { nowait = true })
vim.keymap.set({ "n", "t", "i" }, "<C-g>", Snacks.lazygit.open)

require('blink.cmp').build():pwait()
require('blink.cmp').setup()

require("conform").setup({
    formatters_by_ft = { markdown = { "prettierd" }, html = { "biome" } },
    -- Biome's HTML formatter is off by default
    formatters = { biome = { append_args = { "--html-formatter-enabled=true" } } },
})
vim.keymap.set({ "n", "v" }, "<leader>l", function() require("conform").format({ lsp_format = "fallback" }) end)

require("mini.surround").setup()
require("mini.files").setup { mappings = { go_in = "<Right>", go_in_plus = "<Enter>", go_out_plus = "<Left>" } }
vim.keymap.set("n", "<leader>e", function()
    local path = vim.api.nvim_buf_get_name(0)
    MiniFiles.open(vim.uv.fs_stat(path) and path or nil)
    MiniFiles.reveal_cwd()
end)

-- Diffs show whole files; <leader>f toggles folding of the unchanged lines
vim.opt.diffopt:append('context:99999')
vim.keymap.set('n', '<leader>f', function()
    vim.cmd.set(vim.o.diffopt:find('context:99999') and 'diffopt-=context:99999' or 'diffopt+=context:99999')
end)
vim.keymap.set('n', '<leader>gd', "<cmd>DiffviewToggle --imply-local<cr>")
vim.keymap.set('n', '<leader>gm', "<cmd>DiffviewToggle --imply-local origin/main...HEAD<cr>")
-- Keep <leader>e for mini.files inside diffview too
require("diffview").setup {
    keymaps = {
        view = { { "n", "<leader>e", false } },
        file_panel = { { "n", "<leader>e", false } },
        file_history_panel = { { "n", "<leader>e", false } },
    },
}

require("lualine").setup {
    options = { component_separators = "" },
    sections = {
        lualine_a = { "mode" },
        lualine_b = { { "filename", path = 1 } },
        lualine_c = {},
        lualine_x = { "filetype", "lsp_status" },
        lualine_y = { "%l / %L" },
        lualine_z = {},
    },
}

-- Reopen files at the last cursor position; pcall skips marks that are unset or past the end
vim.api.nvim_create_autocmd("BufReadPost", {
    callback = function(event) pcall(vim.api.nvim_win_set_cursor, 0, vim.api.nvim_buf_get_mark(event.buf, '"')) end,
})

vim.api.nvim_create_autocmd("FileType", {
    callback = function() vim.opt.formatoptions:remove({ "o", "r" }) end,
})

vim.api.nvim_create_autocmd("FileType", {
    pattern = { "markdown", "text", "latex", "tex", "plaintex", "typst", "rst" },
    callback = function()
        vim.opt_local.spell = true
        vim.opt_local.wrap = true
    end,
})

vim.api.nvim_create_autocmd("FileType", { pattern = { "help", "man" }, command = "wincmd L" })

vim.api.nvim_create_autocmd("VimResized", { command = "wincmd =" })

vim.api.nvim_create_autocmd("TextYankPost", { callback = function() vim.hl.on_yank() end })

-- Mouse wheel scrolls the hovered window without focusing it, which skips scrollbind syncing
vim.api.nvim_create_autocmd("WinScrolled", {
    callback = function()
        local win = vim.fn.getmousepos().winid
        if vim.v.event[tostring(win)] and win ~= vim.api.nvim_get_current_win() and vim.wo[win].scrollbind then
            vim.api.nvim_win_call(win, function() vim.cmd("normal! \27") end)
        end
    end,
})

