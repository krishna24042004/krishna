import { Link } from 'react-router-dom'

export default function Brand({ compact = false }) {
  return (
    <Link className={`brand ${compact ? 'brand--compact' : ''}`} to="/">
      <span className="brand-mark" aria-hidden="true">
        <svg
          width={compact ? 17 : 21}
          height={compact ? 17 : 21}
          viewBox="0 0 24 24"
          fill="none"
        >
          <path
            d="M12 3 19 6v5.5c0 4.7-3 7.8-7 9.5-4-1.7-7-4.8-7-9.5V6l7-3Z"
            stroke="currentColor"
            strokeWidth="1.7"
            strokeLinejoin="round"
          />
          <path
            d="m8.5 12.2 2.2 2.2 4.8-5"
            stroke="currentColor"
            strokeWidth="1.7"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </span>
      <span>PHISHGUARD <b>AI</b></span>
    </Link>
  )
}
