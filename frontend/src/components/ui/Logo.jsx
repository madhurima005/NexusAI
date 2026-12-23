export default function Logo({
  size = "md",
  variant = "light",
  compact = false,
  className = "",
}) {
  const sizes = {
    sm: "text-2xl",
    md: "text-3xl",
    lg: "text-4xl",
    xl: "text-5xl",
  };

  const textColor =
    variant === "dark"
      ? "text-[#f5f3ed]"
      : "text-ink";

  const accentColor =
    variant === "dark"
      ? "text-[#8eaf96]"
      : "text-primary";

  return (
    <span
      role="img"
      aria-label="NexusAI"
      className={`inline-flex items-baseline
        select-none font-editorial
        tracking-[-0.06em] leading-none
        ${sizes[size] || sizes.md}
        ${textColor}
        ${className}`}
    >
      {compact ? "n" : "nexus"}

      <span className={accentColor}>.</span>
    </span>
  );
}