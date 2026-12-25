import { beforeEach, describe, expect, it, vi } from 'vitest'

const pdf = vi.hoisted(() => ({
  internal: { pageSize: { getWidth: () => 210, getHeight: () => 297 } },
  splitTextToSize: vi.fn((text) => [text]),
  setTextColor: vi.fn(),
  setFont: vi.fn(),
  setFontSize: vi.fn(),
  text: vi.fn(),
  addPage: vi.fn(),
  getNumberOfPages: vi.fn(() => 1),
  setPage: vi.fn(),
  save: vi.fn(),
}))

vi.mock('jspdf', () => ({
  jsPDF: vi.fn(function MockJsPdf() {
    return pdf
  }),
}))

import { downloadScanReport } from './reports'

describe('scan report generation', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    pdf.getNumberOfPages.mockReturnValue(1)
  })

  it('creates a PDF using saved scan details and a scan-specific filename', async () => {
    await downloadScanReport({
      scan_id: 24,
      url: 'https://secure-login.example.com/verify',
      classification: 'phishing',
      risk_score: 97,
      model_confidence: 0.99,
      created_at: '2026-12-22T09:00:00Z',
      features: { https_enabled: 1, suspicious_keyword_count: 2 },
      explanations: [{ explanation: 'Sensitive keywords appear in the path.' }],
    })

    expect(pdf.splitTextToSize).toHaveBeenCalledWith(
      'Submitted URL: https://secure-login.example.com/verify',
      178,
    )
    expect(pdf.splitTextToSize).toHaveBeenCalledWith(
      'Action: Avoid opening or interacting with this URL.',
      178,
    )
    expect(pdf.save).toHaveBeenCalledWith('phishguard-scan-24-report.pdf')
  })
})
