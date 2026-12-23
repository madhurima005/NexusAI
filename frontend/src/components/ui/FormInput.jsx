import { useId, useState } from "react";
import { Eye, EyeOff } from "lucide-react";

export default function FormInput({
  label,
  type = "text",
  ...props
}) {
  const id = useId();
  const [visible, setVisible] = useState(false);

  const isPassword = type === "password";

  return (
    <div>
      <label
        htmlFor={id}
        className="block text-sm font-medium mb-2"
      >
        {label}
      </label>

      <div className="relative">
        <input
          {...props}
          id={id}
          type={isPassword && visible ? "text" : type}
          className={`w-full border border-border rounded-lg
            px-4 py-3 text-sm bg-white outline-none
            focus:border-primary focus:ring-2
            focus:ring-primary/10 transition
            ${isPassword ? "pr-12" : ""}`}
        />

        {isPassword && (
          <button
            type="button"
            onClick={() => setVisible(!visible)}
            aria-label={visible ? "Hide password" : "Show password"}
            className="absolute right-4 top-1/2
              -translate-y-1/2 text-muted"
          >
            {visible ? <EyeOff size={18} /> : <Eye size={18} />}
          </button>
        )}
      </div>
    </div>
  );
}