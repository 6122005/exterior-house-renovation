const STEPS = [
  { id: 1, label: "Photo", short: "Photo" },
  { id: 2, label: "Mark regions", short: "Regions" },
  { id: 3, label: "Scale", short: "Scale" },
  { id: 4, label: "Materials", short: "Materials" },
  { id: 5, label: "Preview", short: "Preview" },
  { id: 6, label: "Estimate", short: "Estimate" },
  { id: 7, label: "Review", short: "Review" },
];

export default function StepBar({ current, maxReachable, onSelect }) {
  return (
    <nav className="panel panel-accent !p-4 md:!p-5" aria-label="Project steps">
      <ol className="flex items-center justify-between gap-1 overflow-x-auto pb-1 md:gap-0">
        {STEPS.map((step, index) => {
          const active = step.id === current;
          const reachable = step.id <= maxReachable;
          const done = step.id < current;
          const isLast = index === STEPS.length - 1;

          return (
            <li key={step.id} className="flex min-w-0 flex-1 items-center">
              <button
                type="button"
                disabled={!reachable}
                onClick={() => reachable && onSelect(step.id)}
                className={`group flex w-full min-w-[3.25rem] flex-col items-center gap-1.5 disabled:cursor-not-allowed ${
                  reachable ? "cursor-pointer" : ""
                }`}
              >
                <span
                  className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-sm font-semibold transition-all ${
                    active
                      ? "bg-gradient-to-br from-orange-600 to-orange-900 text-white shadow-lg shadow-orange-900/35 ring-4 ring-orange-200/80"
                      : done
                        ? "bg-orange-100 text-orange-900 ring-2 ring-orange-200/60 group-hover:bg-orange-200"
                        : reachable
                          ? "bg-stone-100 text-stone-700 ring-1 ring-stone-200 group-hover:bg-stone-200"
                          : "bg-stone-50 text-stone-400 ring-1 ring-stone-100"
                  }`}
                >
                  {done && !active ? "✓" : step.id}
                </span>
                <span
                  className={`hidden max-w-[5.5rem] truncate text-center text-[11px] font-medium leading-tight sm:block md:text-xs ${
                    active ? "text-orange-900" : done ? "text-stone-700" : "text-stone-500"
                  }`}
                >
                  <span className="md:hidden">{step.short}</span>
                  <span className="hidden md:inline">{step.label}</span>
                </span>
              </button>
              {!isLast && (
                <span
                  className={`mx-0.5 hidden h-0.5 min-w-[0.5rem] flex-1 rounded-full md:block ${
                    step.id < current ? "bg-orange-300" : "bg-stone-200"
                  }`}
                  aria-hidden
                />
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}