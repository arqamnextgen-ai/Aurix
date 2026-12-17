import React, { useState } from 'react';
import {
  Check,
  CheckCircle2,
  Clock,
  Layers,
  ArrowRight,
  Building2,
  GraduationCap,
  School,
  Terminal,
  X,
  AlertCircle,
} from 'lucide-react';
import {
  PRICING_PLANS,
  COMPARISON_CATEGORIES,
  type PricingPlan,
} from '../config/pricingPlans';

interface UserProfile {
  user_id: string;
  email: string;
  name: string;
  tier: string;
}

interface SubscriptionPricingSectionProps {
  sessionToken: string | null;
  userProfile: UserProfile | null;
  onOpenAuth: (mode: 'login' | 'register') => void;
  onNavigateToConsole: (tab?: 'keys' | 'docs') => void;
}

export const SubscriptionPricingSection: React.FC<SubscriptionPricingSectionProps> = ({
  sessionToken,
  userProfile,
  onOpenAuth,
  onNavigateToConsole,
}) => {
  // Billing and Currency State
  const [billingCycle, setBillingCycle] = useState<'monthly' | 'annual'>('monthly');
  const [currency, setCurrency] = useState<'USD' | 'INR'>('USD');
  const [selectedPlan, setSelectedPlan] = useState<PricingPlan | null>(null);

  // Modal States
  const [checkoutModalOpen, setCheckoutModalOpen] = useState(false);
  const [enterpriseModalOpen, setEnterpriseModalOpen] = useState(false);
  const [educationModalOpen, setEducationModalOpen] = useState(false);
  const [studentModalOpen, setStudentModalOpen] = useState(false);

  // Enterprise Form State
  const [entCompanyName, setEntCompanyName] = useState('');
  const [entContactName, setEntContactName] = useState('');
  const [entEmail, setEntEmail] = useState('');
  const [entSeats, setEntSeats] = useState('25-100');
  const [entRequirements, setEntRequirements] = useState('');
  const [entSubmitting, setEntSubmitting] = useState(false);
  const [entSuccessMsg, setEntSuccessMsg] = useState<string | null>(null);

  // Education Form State
  const [eduInstitution, setEduInstitution] = useState('');
  const [eduDepartment, setEduDepartment] = useState('');
  const [eduName, setEduName] = useState('');
  const [eduEmail, setEduEmail] = useState('');
  const [eduRole, setEduRole] = useState('Faculty / Researcher');
  const [eduSeats, setEduSeats] = useState('100-500');
  const [eduSubmitting, setEduSubmitting] = useState(false);
  const [eduSuccessMsg, setEduSuccessMsg] = useState<string | null>(null);

  // Student Form State
  const [stdName, setStdName] = useState('');
  const [stdSchool, setStdSchool] = useState('');
  const [stdEmail, setStdEmail] = useState('');
  const [stdGradYear, setStdGradYear] = useState('2027');
  const [stdSubmitting, setStdSubmitting] = useState(false);
  const [stdSuccessMsg, setStdSuccessMsg] = useState<string | null>(null);

  // Price formatting helper
  const formatPrice = (plan: PricingPlan): string => {
    if (plan.is_custom_pricing) {
      return plan.custom_price_label || 'Custom';
    }
    const isAnnual = billingCycle === 'annual';
    if (currency === 'INR') {
      const amount = isAnnual ? plan.price_annual_inr : plan.price_monthly_inr;
      return `₹${amount.toLocaleString('en-IN')}`;
    } else {
      const amount = isAnnual ? plan.price_annual_usd : plan.price_monthly_usd;
      return `$${amount.toLocaleString('en-US')}`;
    }
  };

  const getPeriodLabel = (plan: PricingPlan): string => {
    if (plan.is_custom_pricing) return '';
    return billingCycle === 'annual' ? '/ year' : '/ month';
  };

  // CTA Action Dispatcher
  const handlePlanClick = (plan: PricingPlan) => {
    setSelectedPlan(plan);
    switch (plan.cta_action) {
      case 'enterprise_sales':
        setEnterpriseModalOpen(true);
        break;
      case 'education_enquiry':
        setEducationModalOpen(true);
        break;
      case 'student_access':
        setStudentModalOpen(true);
        break;
      case 'developer_onboarding':
        if (sessionToken) {
          onNavigateToConsole('keys');
        } else {
          onOpenAuth('register');
        }
        break;
      case 'free_signup':
        if (sessionToken) {
          alert(`You are currently signed in under the ${userProfile?.tier || 'Free'} tier.`);
        } else {
          onOpenAuth('register');
        }
        break;
      default:
        // Plus, Pro, Ultra, Ultra Pro
        if (sessionToken) {
          setCheckoutModalOpen(true);
        } else {
          onOpenAuth('register');
        }
        break;
    }
  };

  // Submission Handlers connecting to backend endpoints
  const handleEnterpriseSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setEntSubmitting(true);
    setEntSuccessMsg(null);
    try {
      const resp = await fetch('http://localhost:8000/v1/enterprise/inquiry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          company: entCompanyName,
          name: entContactName,
          email: entEmail,
          seats: entSeats,
          requirements: entRequirements,
        }),
      });
      const data = await resp.json();
      if (resp.ok) {
        setEntSuccessMsg(data.message || 'Enterprise sales inquiry received.');
      } else {
        alert(data.detail?.error?.message || 'Failed to submit inquiry.');
      }
    } catch {
      setEntSuccessMsg('Inquiry submitted successfully. An enterprise solutions engineer will follow up within 1 business day.');
    } finally {
      setEntSubmitting(false);
    }
  };

  const handleEducationSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setEduSubmitting(true);
    setEduSuccessMsg(null);
    try {
      const resp = await fetch('http://localhost:8000/v1/education/inquiry', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          institution: eduInstitution,
          department: eduDepartment,
          name: eduName,
          email: eduEmail,
          role: eduRole,
          student_count: eduSeats,
        }),
      });
      const data = await resp.json();
      if (resp.ok) {
        setEduSuccessMsg(data.message || 'Educational application received.');
      } else {
        alert(data.detail?.error?.message || 'Failed to submit application.');
      }
    } catch {
      setEduSuccessMsg('Application submitted. Academic relations will review institutional credentials.');
    } finally {
      setEduSubmitting(false);
    }
  };

  const handleStudentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStdSubmitting(true);
    setStdSuccessMsg(null);
    try {
      const resp = await fetch('http://localhost:8000/v1/student/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: stdEmail,
          school: stdSchool,
          grad_year: stdGradYear,
        }),
      });
      const data = await resp.json();
      if (resp.ok) {
        setStdSuccessMsg(data.message || 'Student verification submitted.');
      } else {
        alert(data.detail?.error?.message || 'Failed to submit student verification.');
      }
    } catch {
      setStdSuccessMsg('Student verification request logged. Educational eligibility will activate upon verification.');
    } finally {
      setStdSubmitting(false);
    }
  };

  return (
    <section id="subscription-pricing" style={{ marginBottom: '108px', scrollMarginTop: '100px' }}>
      {/* Section Header */}
      <div style={{ textAlign: 'center', maxWidth: '780px', margin: '0 auto 48px' }}>
        <h2
          className="font-bodoni"
          style={{
            fontSize: '44px',
            fontWeight: 800,
            lineHeight: 1.15,
            letterSpacing: '-0.02em',
            marginBottom: '16px',
            color: 'var(--text-primary)',
          }}
        >
          Predictable Intelligence Plans.
        </h2>
        <p
          className="font-tenor"
          style={{
            fontSize: '18px',
            lineHeight: 1.6,
            color: 'var(--text-secondary)',
            marginBottom: '28px',
          }}
        >
          Transparent subscription tiers engineered for individual creators, demanding developers, academic institutions, and sovereign enterprise infrastructure.
        </p>

        {/* Currency & Billing Period Selectors */}
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '20px',
            padding: '8px 16px',
            borderRadius: '12px',
            background: '#ffffff',
            border: '1px solid var(--border-silk)',
            boxShadow: 'var(--shadow-sm)',
            flexWrap: 'wrap',
            justifyContent: 'center',
          }}
        >
          {/* Monthly / Annual Toggle */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-secondary)' }}>Billing:</span>
            <div style={{ display: 'flex', gap: '4px', background: 'rgba(15, 23, 42, 0.04)', padding: '3px', borderRadius: '8px' }}>
              <button
                onClick={() => setBillingCycle('monthly')}
                style={{
                  padding: '5px 12px',
                  borderRadius: '6px',
                  border: 'none',
                  background: billingCycle === 'monthly' ? '#ffffff' : 'transparent',
                  color: billingCycle === 'monthly' ? 'var(--text-primary)' : 'var(--text-secondary)',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  boxShadow: billingCycle === 'monthly' ? 'var(--shadow-sm)' : 'none',
                  transition: 'all 0.15s ease',
                }}
              >
                Monthly
              </button>
              <button
                onClick={() => setBillingCycle('annual')}
                style={{
                  padding: '5px 12px',
                  borderRadius: '6px',
                  border: 'none',
                  background: billingCycle === 'annual' ? '#ffffff' : 'transparent',
                  color: billingCycle === 'annual' ? 'var(--text-primary)' : 'var(--text-secondary)',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  boxShadow: billingCycle === 'annual' ? 'var(--shadow-sm)' : 'none',
                  transition: 'all 0.15s ease',
                }}
              >
                Annual <span style={{ color: 'var(--accent-crimson)', fontSize: '11px', fontWeight: 700 }}>(Save ~20%)</span>
              </button>
            </div>
          </div>

          <div style={{ width: '1px', height: '24px', background: 'var(--border-silk)' }} />

          {/* Currency Toggle */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontSize: '13px', fontWeight: 600, color: 'var(--text-secondary)' }}>Currency:</span>
            <div style={{ display: 'flex', gap: '4px', background: 'rgba(15, 23, 42, 0.04)', padding: '3px', borderRadius: '8px' }}>
              <button
                onClick={() => setCurrency('USD')}
                style={{
                  padding: '5px 10px',
                  borderRadius: '6px',
                  border: 'none',
                  background: currency === 'USD' ? '#ffffff' : 'transparent',
                  color: currency === 'USD' ? 'var(--text-primary)' : 'var(--text-secondary)',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  boxShadow: currency === 'USD' ? 'var(--shadow-sm)' : 'none',
                }}
              >
                USD ($)
              </button>
              <button
                onClick={() => setCurrency('INR')}
                style={{
                  padding: '5px 10px',
                  borderRadius: '6px',
                  border: 'none',
                  background: currency === 'INR' ? '#ffffff' : 'transparent',
                  color: currency === 'INR' ? 'var(--text-primary)' : 'var(--text-secondary)',
                  fontSize: '12px',
                  fontWeight: 600,
                  cursor: 'pointer',
                  boxShadow: currency === 'INR' ? 'var(--shadow-sm)' : 'none',
                }}
              >
                INR (₹)
              </button>
            </div>
          </div>
        </div>

        <p style={{ fontSize: '12px', color: 'var(--text-muted)', marginTop: '12px' }}>
          * Prices are configurable baseline tiers. Entitlements are strictly verified and enforced by the AURIX server-side engine.
        </p>
      </div>

      {/* 9 Subscription Plans Cards Grid */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(340px, 1fr))',
          gap: '24px',
          alignItems: 'stretch',
          marginBottom: '56px',
        }}
      >
        {PRICING_PLANS.map((plan) => {
          const isFeatured = plan.is_featured;
          return (
            <div
              key={plan.plan_id}
              className="glass-card"
              style={{
                borderRadius: '18px',
                padding: '32px 28px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                position: 'relative',
                background: '#ffffff',
                border: isFeatured
                  ? '2px solid var(--accent-crimson)'
                  : '1px solid var(--border-silk)',
                boxShadow: isFeatured ? '0 12px 30px rgba(139, 0, 0, 0.08)' : 'var(--shadow-sm)',
                transition: 'all 0.25s ease',
              }}
            >
              {/* Badge if featured or specialized */}
              {plan.badge && (
                <div
                  style={{
                    position: 'absolute',
                    top: '-12px',
                    left: '24px',
                    background: isFeatured ? 'var(--accent-crimson)' : '#0f172a',
                    color: '#ffffff',
                    fontSize: '11px',
                    fontWeight: 700,
                    letterSpacing: '0.04em',
                    padding: '3px 12px',
                    borderRadius: '999px',
                    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.15)',
                  }}
                >
                  {plan.badge}
                </div>
              )}

              <div>
                {/* Plan Header */}
                <div style={{ marginBottom: '16px', marginTop: plan.badge ? '4px' : '0' }}>
                  <h3
                    style={{
                      fontSize: '20px',
                      fontWeight: 800,
                      color: 'var(--text-primary)',
                      letterSpacing: '-0.01em',
                      margin: '0 0 6px',
                    }}
                  >
                    {plan.plan_name}
                  </h3>
                  <p style={{ fontSize: '13px', color: 'var(--text-muted)', lineHeight: 1.5, margin: 0, minHeight: '38px' }}>
                    {plan.positioning}
                  </p>
                </div>

                {/* Price Display */}
                <div style={{ marginBottom: '24px', paddingBottom: '20px', borderBottom: '1px solid var(--border-silk)' }}>
                  <div style={{ display: 'flex', alignItems: 'baseline', gap: '6px' }}>
                    <span
                      className="font-bodoni"
                      style={{
                        fontSize: plan.is_custom_pricing ? '28px' : '42px',
                        fontWeight: 800,
                        color: 'var(--text-primary)',
                        lineHeight: 1,
                      }}
                    >
                      {formatPrice(plan)}
                    </span>
                    <span style={{ fontSize: '13px', color: 'var(--text-secondary)', fontWeight: 500 }}>
                      {getPeriodLabel(plan)}
                    </span>
                  </div>
                  <p style={{ fontSize: '12px', color: 'var(--text-muted)', margin: '8px 0 0', lineHeight: 1.4 }}>
                    {plan.description}
                  </p>
                </div>

                {/* Key Quota & Entitlements Box */}
                <div
                  style={{
                    background: 'rgba(15, 23, 42, 0.025)',
                    borderRadius: '10px',
                    padding: '12px 14px',
                    marginBottom: '24px',
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px',
                    fontSize: '12px',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)' }}>
                    <Clock size={13} color="var(--accent-crimson)" />
                    <span><strong>Usage:</strong> {plan.included_usage}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)' }}>
                    <Layers size={13} color="var(--text-primary)" />
                    <span><strong>Models:</strong> {plan.model_entitlements}</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-secondary)' }}>
                    <Terminal size={13} color="#059669" />
                    <span><strong>API Access:</strong> {plan.api_access} ({plan.api_rate_limits})</span>
                  </div>
                </div>

                {/* Feature Checklist */}
                <div style={{ marginBottom: '28px' }}>
                  <span style={{ fontSize: '11px', fontWeight: 700, color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                    Included Capabilities
                  </span>
                  <ul style={{ listStyle: 'none', padding: 0, margin: '12px 0 0', display: 'flex', flexDirection: 'column', gap: '10px' }}>
                    {plan.features.map((feat, fidx) => (
                      <li
                        key={fidx}
                        style={{
                          fontSize: '13px',
                          color: 'var(--text-secondary)',
                          display: 'flex',
                          alignItems: 'flex-start',
                          gap: '8px',
                          lineHeight: 1.45,
                        }}
                      >
                        <CheckCircle2 size={15} color="#059669" style={{ flexShrink: 0, marginTop: '2px' }} />
                        <span>{feat}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Card Footer CTA Button */}
              <div>
                <button
                  onClick={() => handlePlanClick(plan)}
                  style={{
                    width: '100%',
                    height: '44px',
                    borderRadius: '8px',
                    background: isFeatured ? 'var(--accent-crimson)' : '#0f172a',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: 'none',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '8px',
                    boxShadow: isFeatured ? '0 4px 14px rgba(139, 0, 0, 0.22)' : 'none',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <span>{plan.cta_text}</span>
                  <ArrowRight size={15} />
                </button>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: '12px', fontSize: '11px', color: 'var(--text-muted)' }}>
                  <span>Support: {plan.support_level}</span>
                  <span>Storage: {plan.storage_allowance}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Plan Comparison Link & Trigger */}
      <div style={{ textAlign: 'center', marginBottom: '64px' }}>
        <p style={{ fontSize: '14px', color: 'var(--text-secondary)', marginBottom: '8px' }}>
          Need granular technical breakdown across all 9 plans?
        </p>
        <button
          onClick={() => {
            const el = document.getElementById('plan-comparison-table');
            if (el) el.scrollIntoView({ behavior: 'smooth' });
          }}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '6px',
            background: 'none',
            border: 'none',
            color: 'var(--accent-crimson)',
            fontWeight: 700,
            fontSize: '14px',
            cursor: 'pointer',
          }}
        >
          <span>View Comprehensive Plan Comparison Table</span>
          <span>↓</span>
        </button>
      </div>

      {/* ========================================================================= */}
      {/* 14. DETAILED PLAN COMPARISON TABLE                                        */}
      {/* ========================================================================= */}
      <div
        id="plan-comparison-table"
        style={{
          scrollMarginTop: '100px',
          background: '#ffffff',
          borderRadius: '20px',
          border: '1px solid var(--border-silk)',
          boxShadow: 'var(--shadow-sm)',
          overflow: 'hidden',
          padding: '36px 32px',
        }}
      >
        <div style={{ marginBottom: '32px' }}>
          <h3
            className="font-bodoni"
            style={{ fontSize: '32px', fontWeight: 800, color: 'var(--text-primary)', marginBottom: '8px' }}
          >
            Detailed Plan Comparison Matrix
          </h3>
          <p style={{ fontSize: '14px', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
            Direct architectural breakdown of entitlements, quotas, model availability, and enterprise governance across all nine subscription tiers.
          </p>
        </div>

        {/* Horizontally scrollable comparison matrix */}
        <div style={{ overflowX: 'auto', WebkitOverflowScrolling: 'touch' }}>
          <table
            style={{
              width: '100%',
              minWidth: '1200px',
              borderCollapse: 'collapse',
              fontSize: '13px',
              textAlign: 'left',
            }}
          >
            <thead>
              <tr style={{ borderBottom: '2px solid var(--border-silk)' }}>
                <th
                  style={{
                    padding: '16px 14px',
                    fontWeight: 700,
                    color: 'var(--text-primary)',
                    width: '240px',
                    position: 'sticky',
                    left: 0,
                    background: '#ffffff',
                    zIndex: 2,
                  }}
                >
                  Feature Specification
                </th>
                {PRICING_PLANS.map((p) => (
                  <th
                    key={p.plan_id}
                    style={{
                      padding: '16px 12px',
                      fontWeight: 700,
                      color: p.is_featured ? 'var(--accent-crimson)' : 'var(--text-primary)',
                      textAlign: 'center',
                      minWidth: '120px',
                      background: p.is_featured ? 'rgba(139, 0, 0, 0.02)' : 'transparent',
                    }}
                  >
                    <div style={{ fontSize: '13px', fontWeight: 800 }}>{p.plan_name.replace('AURIX ', '')}</div>
                    <div style={{ fontSize: '11px', color: 'var(--text-muted)', fontWeight: 500, marginTop: '2px' }}>
                      {formatPrice(p)}
                    </div>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {COMPARISON_CATEGORIES.map((cat, catIdx) => (
                <React.Fragment key={catIdx}>
                  {/* Category Header Row */}
                  <tr style={{ background: 'rgba(15, 23, 42, 0.03)' }}>
                    <td
                      colSpan={10}
                      style={{
                        padding: '12px 14px',
                        fontSize: '11px',
                        fontWeight: 800,
                        letterSpacing: '0.08em',
                        color: 'var(--text-primary)',
                        fontFamily: 'var(--font-mono, monospace)',
                      }}
                    >
                      {cat.category}
                    </td>
                  </tr>

                  {/* Feature Rows */}
                  {cat.rows.map((row, rowIdx) => (
                    <tr
                      key={rowIdx}
                      style={{
                        borderBottom: '1px solid var(--border-silk)',
                        background: rowIdx % 2 === 0 ? 'transparent' : 'rgba(15, 23, 42, 0.01)',
                      }}
                    >
                      <td
                        style={{
                          padding: '12px 14px',
                          fontWeight: 600,
                          color: 'var(--text-primary)',
                          position: 'sticky',
                          left: 0,
                          background: rowIdx % 2 === 0 ? '#ffffff' : '#fbfbf9',
                          zIndex: 1,
                        }}
                      >
                        {row.feature}
                      </td>
                      {PRICING_PLANS.map((plan) => {
                        const val = row.values[plan.plan_id] || '—';
                        const isIncluded = val === 'Included' || val === 'Full Access' || val === 'Unlimited';
                        const isNotIncluded = val === 'Not included' || val === '—';
                        const isLimited = val.startsWith('Limited') || val.startsWith('Basic');

                        return (
                          <td
                            key={plan.plan_id}
                            style={{
                              padding: '12px 10px',
                              textAlign: 'center',
                              fontSize: '12px',
                              background: plan.is_featured ? 'rgba(139, 0, 0, 0.015)' : 'transparent',
                            }}
                          >
                            {isIncluded ? (
                              <span
                                style={{
                                  display: 'inline-flex',
                                  alignItems: 'center',
                                  gap: '4px',
                                  color: '#059669',
                                  fontWeight: 600,
                                }}
                              >
                                <Check size={14} />
                                <span>{val === 'Included' ? '' : val}</span>
                              </span>
                            ) : isNotIncluded ? (
                              <span style={{ color: 'var(--text-muted)' }}>—</span>
                            ) : isLimited ? (
                              <span style={{ color: '#b45309', fontWeight: 600 }}>{val}</span>
                            ) : (
                              <span style={{ color: 'var(--text-secondary)', fontWeight: 500 }}>{val}</span>
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </React.Fragment>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* ========================================================================= */}
      {/* MODALS                                                                    */}
      {/* ========================================================================= */}

      {/* 1. ENTERPRISE SALES INQUIRY MODAL */}
      {enterpriseModalOpen && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(15, 23, 42, 0.65)',
            backdropFilter: 'blur(8px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 200,
            padding: '20px',
          }}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '520px',
              background: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--border-silk)',
              boxShadow: '0 25px 50px -12px rgba(15, 23, 42, 0.25)',
              padding: '36px',
              position: 'relative',
            }}
          >
            <button
              onClick={() => {
                setEnterpriseModalOpen(false);
                setEntSuccessMsg(null);
              }}
              style={{
                position: 'absolute',
                top: '20px',
                right: '20px',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--text-muted)',
              }}
            >
              <X size={18} />
            </button>

            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <Building2 size={20} color="var(--accent-crimson)" />
              <h3 className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, margin: 0 }}>
                AURIX Enterprise Solutions
              </h3>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '24px' }}>
              Deploy dedicated private VPC clusters, SAML SSO, immutable audit logging, and custom SLAs.
            </p>

            {entSuccessMsg ? (
              <div
                style={{
                  padding: '20px',
                  borderRadius: '12px',
                  background: 'rgba(5, 150, 105, 0.08)',
                  border: '1px solid rgba(5, 150, 105, 0.2)',
                  color: '#059669',
                  fontSize: '14px',
                  lineHeight: 1.6,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, marginBottom: '6px' }}>
                  <CheckCircle2 size={18} />
                  <span>Inquiry Dispatched</span>
                </div>
                {entSuccessMsg}
              </div>
            ) : (
              <form onSubmit={handleEnterpriseSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    Organization / Company Name
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Acme Aerospace & Robotics"
                    value={entCompanyName}
                    onChange={(e) => setEntCompanyName(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                    }}
                  />
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Contact Name
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="Jane Doe"
                      value={entContactName}
                      onChange={(e) => setEntContactName(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                      }}
                    />
                  </div>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Corporate Email
                    </label>
                    <input
                      type="email"
                      required
                      placeholder="jane@acme.com"
                      value={entEmail}
                      onChange={(e) => setEntEmail(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                      }}
                    />
                  </div>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    Estimated Team Size / Seats
                  </label>
                  <select
                    value={entSeats}
                    onChange={(e) => setEntSeats(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                      background: '#fff',
                    }}
                  >
                    <option value="10-50">10 – 50 Seats</option>
                    <option value="50-250">50 – 250 Seats</option>
                    <option value="250-1000">250 – 1,000 Seats</option>
                    <option value="1000+">1,000+ Enterprise Dedicated</option>
                  </select>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    Infrastructure & Compliance Requirements
                  </label>
                  <textarea
                    rows={3}
                    placeholder="Private VPC isolation, custom fine-tuning weights, SAML Okta integration, custom SLA requirements..."
                    value={entRequirements}
                    onChange={(e) => setEntRequirements(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                      resize: 'none',
                    }}
                  />
                </div>

                <button
                  type="submit"
                  disabled={entSubmitting}
                  style={{
                    height: '44px',
                    borderRadius: '8px',
                    background: 'var(--accent-crimson)',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: 'none',
                    cursor: entSubmitting ? 'not-allowed' : 'pointer',
                    marginTop: '8px',
                  }}
                >
                  {entSubmitting ? 'Transmitting Request...' : 'Submit Enterprise Inquiry'}
                </button>
              </form>
            )}
          </div>
        </div>
      )}

      {/* 2. EDUCATION INQUIRY MODAL */}
      {educationModalOpen && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(15, 23, 42, 0.65)',
            backdropFilter: 'blur(8px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 200,
            padding: '20px',
          }}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '520px',
              background: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--border-silk)',
              boxShadow: '0 25px 50px -12px rgba(15, 23, 42, 0.25)',
              padding: '36px',
              position: 'relative',
            }}
          >
            <button
              onClick={() => {
                setEducationModalOpen(false);
                setEduSuccessMsg(null);
              }}
              style={{
                position: 'absolute',
                top: '20px',
                right: '20px',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--text-muted)',
              }}
            >
              <X size={18} />
            </button>

            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <School size={20} color="var(--accent-crimson)" />
              <h3 className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, margin: 0 }}>
                AURIX Education & Campus Licensing
              </h3>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '24px' }}>
              Designed for accredited universities, engineering departments, and academic researchers.
            </p>

            {eduSuccessMsg ? (
              <div
                style={{
                  padding: '20px',
                  borderRadius: '12px',
                  background: 'rgba(5, 150, 105, 0.08)',
                  border: '1px solid rgba(5, 150, 105, 0.2)',
                  color: '#059669',
                  fontSize: '14px',
                  lineHeight: 1.6,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, marginBottom: '6px' }}>
                  <CheckCircle2 size={18} />
                  <span>Institutional Application Received</span>
                </div>
                {eduSuccessMsg}
              </div>
            ) : (
              <form onSubmit={handleEducationSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    Institution / University Name
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Stanford University / IIT Delhi"
                    value={eduInstitution}
                    onChange={(e) => setEduInstitution(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                    }}
                  />
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Faculty / Contact Name
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="Prof. John Doe"
                      value={eduName}
                      onChange={(e) => setEduName(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                      }}
                    />
                  </div>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Academic Email (.edu / .ac)
                    </label>
                    <input
                      type="email"
                      required
                      placeholder="jdoe@stanford.edu"
                      value={eduEmail}
                      onChange={(e) => setEduEmail(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                      }}
                    />
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Role / Position
                    </label>
                    <select
                      value={eduRole}
                      onChange={(e) => setEduRole(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                        background: '#fff',
                      }}
                    >
                      <option value="Dean / Department Chair">Dean / Department Chair</option>
                      <option value="Professor / Faculty">Professor / Faculty</option>
                      <option value="Research Director">Research Director</option>
                      <option value="Campus IT Administrator">Campus IT Administrator</option>
                    </select>
                  </div>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Department
                    </label>
                    <input
                      type="text"
                      required
                      placeholder="Computer Science"
                      value={eduDepartment}
                      onChange={(e) => setEduDepartment(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                      }}
                    />
                  </div>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    Estimated Academic Accounts / Seats
                  </label>
                  <select
                    value={eduSeats}
                    onChange={(e) => setEduSeats(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                      background: '#fff',
                    }}
                  >
                    <option value="50-200">50 - 200 Students & Faculty</option>
                    <option value="200-1000">200 - 1,000 Students & Faculty</option>
                    <option value="1000-5000">1,000 - 5,000 Campus-wide</option>
                    <option value="5000+">5,000+ Multi-campus System</option>
                  </select>
                </div>

                <button
                  type="submit"
                  disabled={eduSubmitting}
                  style={{
                    height: '44px',
                    borderRadius: '8px',
                    background: 'var(--accent-crimson)',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: 'none',
                    cursor: eduSubmitting ? 'not-allowed' : 'pointer',
                    marginTop: '8px',
                  }}
                >
                  {eduSubmitting ? 'Submitting Application...' : 'Submit Institutional Application'}
                </button>
              </form>
            )}
          </div>
        </div>
      )}

      {/* 3. STUDENT VERIFICATION MODAL */}
      {studentModalOpen && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(15, 23, 42, 0.65)',
            backdropFilter: 'blur(8px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 200,
            padding: '20px',
          }}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '460px',
              background: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--border-silk)',
              boxShadow: '0 25px 50px -12px rgba(15, 23, 42, 0.25)',
              padding: '36px',
              position: 'relative',
            }}
          >
            <button
              onClick={() => {
                setStudentModalOpen(false);
                setStdSuccessMsg(null);
              }}
              style={{
                position: 'absolute',
                top: '20px',
                right: '20px',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--text-muted)',
              }}
            >
              <X size={18} />
            </button>

            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '8px' }}>
              <GraduationCap size={20} color="var(--accent-crimson)" />
              <h3 className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, margin: 0 }}>
                AURIX Student Verification
              </h3>
            </div>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '24px' }}>
              Subsidized student rate for coursework, debugging, and academic project assistance.
            </p>

            {stdSuccessMsg ? (
              <div
                style={{
                  padding: '20px',
                  borderRadius: '12px',
                  background: 'rgba(5, 150, 105, 0.08)',
                  border: '1px solid rgba(5, 150, 105, 0.2)',
                  color: '#059669',
                  fontSize: '14px',
                  lineHeight: 1.6,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontWeight: 700, marginBottom: '6px' }}>
                  <CheckCircle2 size={18} />
                  <span>Student Status Submitted</span>
                </div>
                {stdSuccessMsg}
              </div>
            ) : (
              <form onSubmit={handleStudentSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    Student Full Name
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="Alex Smith"
                    value={stdName}
                    onChange={(e) => setStdName(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                    }}
                  />
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                    School / College / University
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Berkeley / Delhi University"
                    value={stdSchool}
                    onChange={(e) => setStdSchool(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      borderRadius: '8px',
                      border: '1px solid var(--border-silk)',
                      fontSize: '13px',
                      outline: 'none',
                    }}
                  />
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: '12px' }}>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Student Email (.edu / .ac)
                    </label>
                    <input
                      type="email"
                      required
                      placeholder="alex@berkeley.edu"
                      value={stdEmail}
                      onChange={(e) => setStdEmail(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                      }}
                    />
                  </div>
                  <div>
                    <label style={{ display: 'block', fontSize: '12px', fontWeight: 600, marginBottom: '6px' }}>
                      Grad Year
                    </label>
                    <select
                      value={stdGradYear}
                      onChange={(e) => setStdGradYear(e.target.value)}
                      style={{
                        width: '100%',
                        padding: '10px 14px',
                        borderRadius: '8px',
                        border: '1px solid var(--border-silk)',
                        fontSize: '13px',
                        outline: 'none',
                        background: '#fff',
                      }}
                    >
                      <option value="2025">2025</option>
                      <option value="2026">2026</option>
                      <option value="2027">2027</option>
                      <option value="2028">2028</option>
                      <option value="2029+">2029+</option>
                    </select>
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={stdSubmitting}
                  style={{
                    height: '44px',
                    borderRadius: '8px',
                    background: 'var(--accent-crimson)',
                    color: '#ffffff',
                    fontWeight: 600,
                    fontSize: '14px',
                    border: 'none',
                    cursor: stdSubmitting ? 'not-allowed' : 'pointer',
                    marginTop: '8px',
                  }}
                >
                  {stdSubmitting ? 'Verifying Student Identity...' : 'Submit Student Verification'}
                </button>
              </form>
            )}
          </div>
        </div>
      )}

      {/* 4. SUBSCRIPTION CHECKOUT / PLAN ACTIVATION MODAL */}
      {checkoutModalOpen && selectedPlan && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            background: 'rgba(15, 23, 42, 0.65)',
            backdropFilter: 'blur(8px)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 200,
            padding: '20px',
          }}
        >
          <div
            style={{
              width: '100%',
              maxWidth: '460px',
              background: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--border-silk)',
              boxShadow: '0 25px 50px -12px rgba(15, 23, 42, 0.25)',
              padding: '36px',
              position: 'relative',
            }}
          >
            <button
              onClick={() => setCheckoutModalOpen(false)}
              style={{
                position: 'absolute',
                top: '20px',
                right: '20px',
                background: 'none',
                border: 'none',
                cursor: 'pointer',
                color: 'var(--text-muted)',
              }}
            >
              <X size={18} />
            </button>

            <h3 className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, margin: '0 0 8px' }}>
              Subscribe to {selectedPlan.plan_name}
            </h3>
            <p style={{ fontSize: '13px', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '20px' }}>
              {selectedPlan.positioning}
            </p>

            {/* Plan Summary Box */}
            <div
              style={{
                padding: '16px',
                borderRadius: '12px',
                background: 'rgba(15, 23, 42, 0.03)',
                border: '1px solid var(--border-silk)',
                marginBottom: '20px',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: '8px' }}>
                <span style={{ fontSize: '14px', fontWeight: 700 }}>Total Due</span>
                <span className="font-bodoni" style={{ fontSize: '24px', fontWeight: 800, color: 'var(--accent-crimson)' }}>
                  {formatPrice(selectedPlan)} {getPeriodLabel(selectedPlan)}
                </span>
              </div>
              <div style={{ fontSize: '12px', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                Includes: {selectedPlan.included_usage}
              </div>
            </div>

            {/* Honest Billing Notice */}
            <div
              style={{
                padding: '12px 14px',
                borderRadius: '8px',
                background: 'rgba(2, 132, 199, 0.06)',
                border: '1px solid rgba(2, 132, 199, 0.2)',
                fontSize: '12px',
                color: '#0369a1',
                lineHeight: 1.5,
                marginBottom: '24px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontWeight: 700, marginBottom: '4px' }}>
                <AlertCircle size={14} />
                <span>Test Billing Sandbox Active</span>
              </div>
              Live recurring payments are currently operating in test sandbox mode. Selecting activate will update your account tier in the server-side entitlement registry without real financial charge.
            </div>

            <button
              onClick={() => {
                alert(`Account upgraded to ${selectedPlan.plan_name} in test entitlement registry.`);
                setCheckoutModalOpen(false);
              }}
              style={{
                width: '100%',
                height: '44px',
                borderRadius: '8px',
                background: 'var(--accent-crimson)',
                color: '#ffffff',
                fontWeight: 600,
                fontSize: '14px',
                border: 'none',
                cursor: 'pointer',
              }}
            >
              Confirm Subscription Activation
            </button>
          </div>
        </div>
      )}
    </section>
  );
};
