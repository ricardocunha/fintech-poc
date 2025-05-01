import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { App } from '../App'

const okJson = (payload) => ({ ok: true, json: async () => payload })

afterEach(() => {
  vi.restoreAllMocks()
})

describe('App', () => {
  it('renders both interview tracks', () => {
    vi.spyOn(global, 'fetch').mockResolvedValue(okJson([]))

    render(<App />)

    expect(screen.getByRole('heading', { name: 'Track 1: Payments' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Track 3: GRC / KYC' })).toBeInTheDocument()
    expect(screen.getByText('Payments + GRC Intelligence Console')).toBeInTheDocument()
  })

  it('submits a payment and renders it in the table', async () => {
    const payment = {
      id: 'pay_123',
      user_id: 'user_pay',
      amount_usd: 180,
      destination_wallet: '0xabc123456789',
      status: 'settled',
      risk_score: 0.12,
      tx_hash: '0xaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa',
    }

    const fetchMock = vi
      .spyOn(global, 'fetch')
      .mockResolvedValueOnce(okJson({ id: payment.id }))
      .mockResolvedValueOnce(okJson([payment]))

    render(<App />)

    const userInputs = screen.getAllByLabelText('User ID')
    await userEvent.type(userInputs[0], payment.user_id)
    await userEvent.click(screen.getByRole('button', { name: 'Create Payment' }))

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        'http://localhost:8000/api/v1/payments',
        expect.objectContaining({ method: 'POST' })
      )
    })

    expect(await screen.findByText('pay_123')).toBeInTheDocument()
    expect(screen.getByText('settled')).toBeInTheDocument()
  })

  it('submits a KYC case and renders signals', async () => {
    const kycCase = {
      id: 'kyc_123',
      user_id: 'user_kyc',
      full_name: 'State Minister',
      country_code: 'IR',
      declared_monthly_volume_usd: 4200,
      wallet_address: '0x00112233',
      status: 'flagged',
      risk_score: 0.88,
      signals: ['high_risk_country', 'pep_hit'],
    }

    const fetchMock = vi
      .spyOn(global, 'fetch')
      .mockResolvedValueOnce(okJson({ id: kycCase.id }))
      .mockResolvedValueOnce(okJson([kycCase]))

    render(<App />)

    const userInputs = screen.getAllByLabelText('User ID')
    await userEvent.type(userInputs[1], kycCase.user_id)
    await userEvent.type(screen.getByLabelText('Full Name'), kycCase.full_name)

    const countryInput = screen.getByLabelText('Country (ISO2)')
    await userEvent.clear(countryInput)
    await userEvent.type(countryInput, kycCase.country_code)

    await userEvent.click(screen.getByRole('button', { name: 'Run KYC' }))

    await waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        'http://localhost:8000/api/v1/grc/kyc-cases',
        expect.objectContaining({ method: 'POST' })
      )
    })

    const kycSection = screen.getByRole('heading', { name: 'Recent KYC Cases' }).closest('section')
    expect(kycSection).not.toBeNull()
    const scoped = within(kycSection)
    expect(await scoped.findByText('kyc_123')).toBeInTheDocument()
    expect(scoped.getByText('flagged')).toBeInTheDocument()
    expect(scoped.getByText('high_risk_country, pep_hit')).toBeInTheDocument()
  })
})
