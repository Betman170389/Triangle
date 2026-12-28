export function BrandMark({
  className = "h-6 w-6",
}: {
  className?: string;
}) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 32 32"
      fill="none"
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="tri-mark-grad" x1="0" y1="32" x2="32" y2="0" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#0F172A" />
          <stop offset="1" stopColor="#1E3A8A" />
        </linearGradient>
        <linearGradient id="tri-mark-accent" x1="16" y1="6" x2="16" y2="25" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#F97316" />
          <stop offset="1" stopColor="#FBBF24" />
        </linearGradient>
      </defs>
      <rect width="32" height="32" rx="7.5" fill="url(#tri-mark-grad)" />
      {/* Triangle geometric mark */}
      <path
        d="M16 6.5L25.5 24H6.5L16 6.5Z"
        stroke="url(#tri-mark-accent)"
        strokeWidth="2.4"
        strokeLinejoin="round"
        fill="none"
      />
      <path
        d="M16 12.5L20.5 21H11.5L16 12.5Z"
        fill="#ffffff"
        fillOpacity="0.92"
      />
    </svg>
  );
}
