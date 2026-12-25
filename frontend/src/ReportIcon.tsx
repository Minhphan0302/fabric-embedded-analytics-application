import type { ReactNode } from 'react';

const icons: Record<string, ReactNode> = {
    RPT001: (
        <>
            <rect x="3" y="3" width="7" height="9" rx="1.5"/>
            <rect x="14" y="3" width="7" height="5" rx="1.5"/>
            <rect x="14" y="12" width="7" height="9" rx="1.5"/>
            <rect x="3" y="16" width="7" height="5" rx="1.5"/>
        </>
    ),
    RPT002: (
        <>
            <rect x="5" y="4" width="14" height="17" rx="2"/>
            <rect x="9" y="2" width="6" height="4" rx="1"/>
            <path d="m8 11 1 1 2-2 M13 11h3 M8 16h8"/>
        </>
    ),
    RPT003: (
        <>
            <path d="M3 12h4l3-8 4 16 3-8h4"/>
        </>
    ),
    RPT004: (
        <>
            <rect x="3" y="5" width="18" height="16" rx="2"/>
            <path d="M7 3v4 M17 3v4 M3 10h18"/>
            <circle cx="12" cy="15.5" r="3.5"/>
            <path d="M12 13.5v2l1.5 1"/>
        </>
    ),
    RPT005: (
        <>
            <rect x="3" y="5" width="18" height="15" rx="2"/>
            <path d="M3 9h18"/>
            <path d="M21 12h-6a2 2 0 0 0 0 4h6"/>
            <path d="M15 14h.01"/>
        </>
    ),
    RPT006: (
        <>
            <path d="M20 3C8 3 4 7 4 13a7 7 0 0 0 7 7C17 20 21 14 20 3Z"/>
            <path d="M3 21 15 9"/>
        </>
    ),
    RPT007: (
        <>
            <rect x="2" y="5" width="12" height="12" rx="1"/>
            <path d="M14 9h4l4 4v4h-8"/>
            <circle cx="6" cy="18" r="2"/>
            <circle cx="18" cy="18" r="2"/>
        </>
    ),
    RPT008: (
        <>
            <path d="M21 11a8 8 0 0 1-8 8H9l-5 3v-6a8 8 0 0 1-1-5 8 8 0 0 1 8-8h2a8 8 0 0 1 8 8Z"/>
            <path d="M12 15 8.5 11.5a2 2 0 0 1 3.5-2 2 2 0 0 1 3.5 2Z"/>
        </>
    )
};

export default function ReportIcon(
    { reportId }: { reportId: string }
) {
    return (
        <svg
            className="report-nav-icon"
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.65"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
            focusable="false"
        >
            {icons[reportId] ?? (
                <rect x="4" y="4" width="16" height="16" rx="2"/>
            )}
        </svg>
    );
}
