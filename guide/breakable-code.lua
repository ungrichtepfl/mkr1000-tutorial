-- Pandoc Lua filter (LaTeX output only): let long inline code break across
-- lines. pdflatex never breaks inside \texttt, so long paths and identifiers
-- run past the margin or over the next table column. This filter emits the
-- inline code itself and allows a line break after / _ . - and , and inside
-- camelCase names.

local latex_escapes = {
  ["\\"] = "\\textbackslash{}",
  ["{"] = "\\{",
  ["}"] = "\\}",
  ["$"] = "\\$",
  ["&"] = "\\&",
  ["#"] = "\\#",
  ["^"] = "\\textasciicircum{}",
  ["_"] = "\\_",
  ["%"] = "\\%",
  ["~"] = "\\textasciitilde{}",
}

local break_after = { ["/"] = true, ["_"] = true, ["."] = true, ["-"] = true, [","] = true }

function Code(el)
  if not FORMAT:match("latex") then
    return nil
  end
  local parts = {}
  local prev = ""
  for ch in el.text:gmatch(".") do
    -- camelCase: allow a break before an upper-case letter after a lower-case one
    if ch:match("%u") and prev:match("%l") then
      table.insert(parts, "\\allowbreak{}")
    end
    table.insert(parts, latex_escapes[ch] or ch)
    if break_after[ch] then
      table.insert(parts, "\\allowbreak{}")
    end
    prev = ch
  end
  return pandoc.RawInline("latex", "\\texttt{" .. table.concat(parts) .. "}")
end
