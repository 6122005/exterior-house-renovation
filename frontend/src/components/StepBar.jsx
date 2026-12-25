export default function StepBar({ current }) {
  const steps = [
    { id: 1, label: "Photo" },
    { id: 2, label: "Mark regions" },
    { id: 3, label: "Scale" },
    { id: 4, label: "Materials" },
    { id: 5, label: "Preview" },
    { id: 6, label: "Estimate" },
  ];

  return (
    <ol className="flex flex-wrap gap-2">
      {steps.map((step) => {
        const active = step.id === current;
        const done = step.id < current;
        return (
          <li
            key={step.id}
            className={`rounded-full px-3 py-1 text-sm ${
              active
                ? "bg-orange-800 text-white"
                : done
                  ? "bg-orange-100 text-orange-900"
                  : "bg-stone-200 text-stone-600"
            }`}
          >
            {step.id}. {step.label}
          </li>
        );
      })}
    </ol>
  );
}
