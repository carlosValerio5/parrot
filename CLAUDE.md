# Project rules

This project is Python. The rules below are adapted from the Linux kernel
coding style (https://www.kernel.org/doc/html/v4.10/process/coding-style.html)
— its C-only mechanics (brace placement, tabs, typedefs, inline asm) are
dropped, but the underlying principles are kept and translated to Python.

1. **Indentation is a smell, not just a style choice.** The kernel uses wide
   indentation specifically so deep nesting hurts and gets refactored away.
   Same intent here: if a function needs more than 3 levels of indentation,
   restructure it (early return, `continue`, extract a helper) instead of
   nesting deeper.

2. **Keep lines under 99 characters.** A line that won't fit is usually a
   sign a statement is doing too much — split it up rather than just
   wrapping it.

3. **Naming**: descriptive names for anything with broad scope (module-level
   functions, public config keys); short conventional names for tight-scope
   locals (`i`/`j` for loop indices, `tmp` for a throwaway). Never encode
   type in a name (no Hungarian notation). `snake_case` throughout.

4. **Functions do one thing.** Keep them short enough to read in one screen.
   If a function's local-variable count creeps past ~5-7, it's almost
   certainly doing more than one job — split it.

5. **One exit path per function.** Don't scatter duplicate cleanup or
   error-handling logic across multiple early returns. Prefer a single
   `return`, or `try`/`finally`/a context manager for cleanup — the Python
   equivalent of the kernel's centralized `goto out:` cleanup pattern.

6. **Comments explain why, not what.** Don't restate what the next line
   obviously does. A comment earns its place only when it captures a
   non-obvious constraint, a workaround, or a reason a reader couldn't
   otherwise infer.

7. **Avoid unneeded abstraction.** Don't wrap a plain value in a class or
   type alias unless it hides something genuinely opaque. A dict or
   dataclass beats a speculative wrapper (the kernel's "don't use a
   typedef that just obscures a plain type," applied to Python).

8. **Prefer a plain function over metaprogramming tricks.** If a decorator,
   dynamic attribute magic, or similar could be replaced by a normal
   function call, use the normal function call.
