/**
 * AURIX Centralized Pricing & Subscription Configuration
 * 
 * Configurable source of truth for the 9 subscription tiers:
 * 1. AURIX FREE
 * 2. AURIX PLUS
 * 3. AURIX PRO
 * 4. AURIX ULTRA
 * 5. AURIX ULTRA PRO
 * 6. AURIX ENTERPRISE
 * 7. AURIX EDUCATION
 * 8. AURIX STUDENT
 * 9. AURIX DEVELOPER
 * 
 * Note: Prices are configurable baseline amounts. Commercial production billing 
 * integrates with the backend entitlement engine.
 */

export interface PricingPlan {
  plan_id: string;
  plan_name: string;
  description: string;
  positioning: string;
  price_monthly_usd: number;
  price_annual_usd: number;
  price_monthly_inr: number;
  price_annual_inr: number;
  is_custom_pricing?: boolean;
  custom_price_label?: string;
  currency: 'USD' | 'INR';
  billing_period: 'monthly' | 'annual';
  features: string[];
  included_usage: string;
  usage_reset_period: 'daily' | 'monthly';
  model_entitlements: string;
  agent_entitlements: string;
  api_access: 'Disabled' | 'Limited Trial' | 'Included' | 'Full Access' | 'Enterprise Custom';
  api_rate_limits: string;
  storage_allowance: string;
  support_level: string;
  availability: 'Available' | 'Contact Sales' | 'Application Required';
  eligibility_rules?: string;
  cta_text: string;
  cta_action: 
    | 'free_signup'
    | 'choose_plus'
    | 'choose_pro'
    | 'choose_ultra'
    | 'choose_ultra_pro'
    | 'enterprise_sales'
    | 'education_enquiry'
    | 'student_access'
    | 'developer_onboarding';
  is_featured?: boolean;
  badge?: string;
}

export const PRICING_PLANS: PricingPlan[] = [
  // 1. AURIX FREE
  {
    plan_id: 'aurix_free',
    plan_name: 'AURIX FREE',
    positioning: 'Experience AURIX and get started with AI.',
    description: 'Essential conversational intelligence and document tools for everyone.',
    price_monthly_usd: 0,
    price_annual_usd: 0,
    price_monthly_inr: 0,
    price_annual_inr: 0,
    currency: 'USD',
    billing_period: 'monthly',
    features: [
      'Basic conversational AI',
      'Access to eligible entry-level models',
      'Limited daily or monthly usage',
      'Basic file uploads where supported',
      'Basic document assistance',
      'Limited reasoning tasks',
      'Basic chat history',
      'Standard response priority',
      'Access to available free tools',
      'Community or self-service help',
    ],
    included_usage: '100 messages/day • 500k tokens/mo',
    usage_reset_period: 'daily',
    model_entitlements: 'AURIX ORIGIN 1.0 (Standard)',
    agent_entitlements: 'Basic single-step agents (2/day)',
    api_access: 'Disabled',
    api_rate_limits: 'N/A',
    storage_allowance: '10 MB',
    support_level: 'Community & Self-Service',
    availability: 'Available',
    cta_text: 'Get Started Free',
    cta_action: 'free_signup',
  },

  // 2. AURIX PLUS
  {
    plan_id: 'aurix_plus',
    plan_name: 'AURIX PLUS',
    positioning: 'More room for everyday AI productivity.',
    description: 'Expanded capacity, voice synthesis, and faster inference for daily workflows.',
    price_monthly_usd: 20,
    price_annual_usd: 190,
    price_monthly_inr: 1699,
    price_annual_inr: 16990,
    currency: 'USD',
    billing_period: 'monthly',
    features: [
      'Higher usage allowance than Free',
      'Expanded access to eligible models',
      'Longer conversations with extended context',
      'More file and document workflows',
      'Improved limits for reasoning',
      'Access to additional productivity tools',
      'Expanded conversation history',
      'Better usage allowance for multimodal tasks',
      'Standard email support',
    ],
    included_usage: '500 messages/day • 3M tokens/mo',
    usage_reset_period: 'monthly',
    model_entitlements: 'ORIGIN 1.0 & 2.0, NOVA 1.0',
    agent_entitlements: 'Multi-step productivity agents (10/day)',
    api_access: 'Disabled',
    api_rate_limits: 'N/A',
    storage_allowance: '50 MB',
    support_level: 'Standard Email Support',
    availability: 'Available',
    cta_text: 'Choose Plus',
    cta_action: 'choose_plus',
  },

  // 3. AURIX PRO
  {
    plan_id: 'aurix_pro',
    plan_name: 'AURIX PRO',
    positioning: 'Advanced intelligence for demanding individual work.',
    description: 'Deep mathematical reasoning, coding suites, and autonomous execution.',
    price_monthly_usd: 50,
    price_annual_usd: 480,
    price_monthly_inr: 4199,
    price_annual_inr: 40990,
    currency: 'USD',
    billing_period: 'monthly',
    is_featured: true,
    badge: 'Popular for Professionals',
    features: [
      'Higher usage limits than Plus',
      'Access to eligible advanced reasoning models',
      'Coding and software development assistance',
      'Advanced research workflows & document export',
      'Expanded file analysis & AST transforms',
      'More complex task planning',
      'Increased access to eligible AI agents',
      'Expanded multimodal capabilities (Vision & Audio)',
      'Priority processing where supported',
      'Developer API access included (standard quotas)',
    ],
    included_usage: '2,000 messages/day • 15M tokens/mo',
    usage_reset_period: 'monthly',
    model_entitlements: 'ORIGIN, NOVA, QUANTA, SPECTRA, VECTOR, GENESIS',
    agent_entitlements: 'Full Autonomous Agent Workflows (50/day)',
    api_access: 'Included',
    api_rate_limits: '60 RPM (Developer Gate)',
    storage_allowance: '250 MB',
    support_level: 'Priority Email Support',
    availability: 'Available',
    cta_text: 'Choose Pro',
    cta_action: 'choose_pro',
  },

  // 4. AURIX ULTRA
  {
    plan_id: 'aurix_ultra',
    plan_name: 'AURIX ULTRA',
    positioning: 'Extended capacity for intensive AI workflows.',
    description: 'Swarm consensus, 1M token context window, and deep scientific modeling.',
    price_monthly_usd: 120,
    price_annual_usd: 1150,
    price_monthly_inr: 9999,
    price_annual_inr: 99990,
    currency: 'USD',
    billing_period: 'monthly',
    features: [
      'Higher configured quotas than Pro',
      'Access to eligible premium models (SYNAPSE, ENTROPY, EPOCH)',
      'Increased complex-task allowances',
      'Expanded autonomous-agent execution & background tasks',
      'Larger project and artifact allowances',
      'Higher limits for supported media workflows',
      'Expanded research and analysis capabilities',
      'Increased concurrency (up to 20 parallel tasks)',
      'Priority queue access where configured',
      'Expanded API rate limits and token budgets',
    ],
    included_usage: '5,000 messages/day • 45M tokens/mo',
    usage_reset_period: 'monthly',
    model_entitlements: 'All families through EPOCH & SYNAPSE',
    agent_entitlements: 'Multi-Agent Swarm Orchestration (200/day)',
    api_access: 'Included',
    api_rate_limits: '180 RPM (High Throughput)',
    storage_allowance: '1 GB',
    support_level: 'Priority Technical Support',
    availability: 'Available',
    cta_text: 'Choose Ultra',
    cta_action: 'choose_ultra',
  },

  // 5. AURIX ULTRA PRO
  {
    plan_id: 'aurix_ultra_pro',
    plan_name: 'AURIX ULTRA PRO',
    positioning: 'Maximum individual capacity for advanced AI workflows.',
    description: 'Unrestricted flagship APEX Frontier intelligence with highest single-user priority.',
    price_monthly_usd: 250,
    price_annual_usd: 2400,
    price_monthly_inr: 20999,
    price_annual_inr: 209990,
    currency: 'USD',
    billing_period: 'monthly',
    badge: 'Flagship Power',
    features: [
      'Higher configured quotas than Ultra',
      'Access to eligible flagship models (AURIX APEX)',
      'Expanded reasoning and full-stack coding workflows',
      'Higher agent execution allowances (1,000/day)',
      'Expanded supported multimodal generation (Studio Video & Audio)',
      'Higher configured concurrency (50 parallel slots)',
      'Increased project and storage allowances',
      'Advanced automation & sovereign DAG workflows',
      'Priority dedicated queue & SLA support',
      'Expanded API capabilities & Webhook delivery',
    ],
    included_usage: '15,000 messages/day • 150M tokens/mo',
    usage_reset_period: 'monthly',
    model_entitlements: 'All Model Families including Flagship APEX',
    agent_entitlements: 'Maximum Autonomous Swarm Capacity (1,000/day)',
    api_access: 'Full Access',
    api_rate_limits: '300 RPM (Dedicated Queue)',
    storage_allowance: '5 GB',
    support_level: '24/7 Priority Dedicated Support',
    availability: 'Available',
    cta_text: 'Choose Ultra Pro',
    cta_action: 'choose_ultra_pro',
  },

  // 6. AURIX ENTERPRISE
  {
    plan_id: 'aurix_enterprise',
    plan_name: 'AURIX ENTERPRISE',
    positioning: 'Secure, governed AI infrastructure for organizations.',
    description: 'Dedicated tenancy, SAML SSO, immutable audit logging, and custom private VPC.',
    price_monthly_usd: 0,
    price_annual_usd: 0,
    price_monthly_inr: 0,
    price_annual_inr: 0,
    is_custom_pricing: true,
    custom_price_label: 'Custom Contract',
    currency: 'USD',
    billing_period: 'annual',
    badge: 'Enterprise Governance',
    features: [
      'Organization and team management with multi-tenant isolation',
      'Centralized administration & Role-Based Access Controls (RBAC)',
      'Configurable usage policies and quota caps by team',
      'Organization-level usage reporting & analytics',
      'Immutable cryptographic audit logging (SHA-256 hash chaining)',
      'Team and department workspace segmentation',
      'Enterprise API access with custom SLAs',
      'Higher configurable rate limits & dedicated throughput',
      'Supported SAML / Okta / Azure AD SSO integrations',
      'Configurable data retention & private on-prem options',
      'Dedicated technical account executive & SLA guarantees',
      'Custom procurement, invoice billing, and master services contract',
    ],
    included_usage: 'Custom organizational quotas & unlimited seat pooling',
    usage_reset_period: 'monthly',
    model_entitlements: 'Entire AURIX Catalog + Custom Fine-Tuned Weights',
    agent_entitlements: 'Enterprise Swarm Infrastructure (Custom Allocation)',
    api_access: 'Enterprise Custom',
    api_rate_limits: 'Custom Dedicated SLAs (1,000+ RPM)',
    storage_allowance: '25 GB+ Configurable',
    support_level: 'Dedicated TAM & 99.99% Uptime SLA',
    availability: 'Contact Sales',
    cta_text: 'Contact Enterprise Sales',
    cta_action: 'enterprise_sales',
  },

  // 7. AURIX EDUCATION
  {
    plan_id: 'aurix_education',
    plan_name: 'AURIX EDUCATION',
    positioning: 'AI tools for educational institutions and academic teams.',
    description: 'Designed for universities, colleges, and research departments with campus licensing.',
    price_monthly_usd: 0,
    price_annual_usd: 0,
    price_monthly_inr: 0,
    price_annual_inr: 0,
    is_custom_pricing: true,
    custom_price_label: 'Institutional Pricing',
    currency: 'USD',
    billing_period: 'annual',
    eligibility_rules: 'Accredited university, college, school, or academic research department.',
    features: [
      'Institution-managed student and faculty accounts',
      'Educational AI workflows & pedagogical guardrails',
      'Study and research assistance for academic teams',
      'Document and course-material analysis with citation tracing',
      'Classroom and department shared project workspaces',
      'Configurable institutional access controls & roster sync',
      'Usage management & faculty budget allocation',
      'Administrative controls with zero academic integrity leaks',
      'Shared academic resources & departmental model quotas',
      'Institution-level API access where approved for research labs',
      'Dedicated educational onboarding & curriculum integration',
    ],
    included_usage: 'Institutional pooling based on active student/faculty seats',
    usage_reset_period: 'monthly',
    model_entitlements: 'ORIGIN, NOVA, QUANTA, VECTOR & Approved Research Models',
    agent_entitlements: 'Classroom & Academic Research Agents',
    api_access: 'Included',
    api_rate_limits: '120 RPM (Institutional Pool)',
    storage_allowance: '10 GB per Department',
    support_level: 'Institutional Academic Support',
    availability: 'Application Required',
    cta_text: 'Explore Education',
    cta_action: 'education_enquiry',
  },

  // 8. AURIX STUDENT
  {
    plan_id: 'aurix_student',
    plan_name: 'AURIX STUDENT',
    positioning: 'Affordable AI assistance for students and learners.',
    description: 'Subsidized personal intelligence for coursework, debugging, and research.',
    price_monthly_usd: 9,
    price_annual_usd: 85,
    price_monthly_inr: 749,
    price_annual_inr: 7490,
    currency: 'USD',
    billing_period: 'monthly',
    badge: 'Verified Student Rate',
    eligibility_rules: 'Requires valid .edu or accredited institution student email verification.',
    features: [
      'Comprehensive study & exam preparation assistance',
      'Programming, debugging, and code explanation help',
      'Assignment and course project drafting & review',
      'Document summarization & academic paper analysis',
      'Research assistance with structured citations',
      'Presentation and slide preparation tools',
      'Limited access to advanced reasoning models (QUANTA)',
      'Student project workspaces & notes sync',
      'Student-friendly usage allowances (higher than Free)',
      'Verified student discount rate',
    ],
    included_usage: '600 messages/day • 4M tokens/mo',
    usage_reset_period: 'monthly',
    model_entitlements: 'ORIGIN, NOVA, and student quota for QUANTA & VECTOR',
    agent_entitlements: 'Study & Coding Agents (15/day)',
    api_access: 'Limited Trial',
    api_rate_limits: '30 RPM',
    storage_allowance: '100 MB',
    support_level: 'Standard Student Support',
    availability: 'Available',
    cta_text: 'Get Student Access',
    cta_action: 'student_access',
  },

  // 9. AURIX DEVELOPER
  {
    plan_id: 'aurix_developer',
    plan_name: 'AURIX DEVELOPER',
    positioning: 'Build and integrate AI applications using the AURIX API.',
    description: 'Developer gateway with programmatic token metering, API keys, and SDK bindings.',
    price_monthly_usd: 0,
    price_annual_usd: 0,
    price_monthly_inr: 0,
    price_annual_inr: 0,
    is_custom_pricing: true,
    custom_price_label: 'Pay-As-You-Go',
    currency: 'USD',
    billing_period: 'monthly',
    badge: 'Programmatic API',
    features: [
      'Authenticated API access with cryptographic token verification',
      'Developer dashboard & live telemetry console',
      'Cryptographic API key creation and instant revocation',
      'Usage and quota visibility with real token accounting',
      'Available model listing with OpenAI SDK compatibility',
      'Request history and zero-trust audit logging',
      'Configurable rate-limit information & telemetry',
      'Error diagnostics with standardized error codes',
      'SDK examples in Python, TypeScript/Node.js, and cURL',
      'Server-Sent Events (SSE) streaming capabilities',
      'Agent API access and multimodal endpoints where configured',
      'Project-level credential management & scopes',
    ],
    included_usage: 'Pay-as-you-go based on consumed prompt & completion tokens',
    usage_reset_period: 'monthly',
    model_entitlements: 'All API-Eligible Models (ORIGIN, NOVA, VECTOR, QUANTA)',
    agent_entitlements: 'API-Triggered Agent Tasks (Metered)',
    api_access: 'Full Access',
    api_rate_limits: '60 RPM (Scalable with Verified Usage)',
    storage_allowance: '500 MB',
    support_level: 'Developer Community & API Support',
    availability: 'Available',
    cta_text: 'Start Building',
    cta_action: 'developer_onboarding',
  },
];

// Categories and rows for the Detailed Plan Comparison Table
export interface ComparisonCategory {
  category: string;
  rows: {
    feature: string;
    description?: string;
    values: Record<string, string>; // plan_id -> value string ("Included", "Limited", "Add-on", "Not included", "Contact sales", or specific metric)
  }[];
}

export const COMPARISON_CATEGORIES: ComparisonCategory[] = [
  {
    category: 'GENERAL ACCESS',
    rows: [
      {
        feature: 'Conversational AI',
        values: {
          aurix_free: 'Included',
          aurix_plus: 'Included',
          aurix_pro: 'Included',
          aurix_ultra: 'Included',
          aurix_ultra_pro: 'Included',
          aurix_enterprise: 'Included',
          aurix_education: 'Included',
          aurix_student: 'Included',
          aurix_developer: 'Included (API)',
        },
      },
      {
        feature: 'Conversation History',
        values: {
          aurix_free: 'Basic (7 Days)',
          aurix_plus: 'Extended (90 Days)',
          aurix_pro: 'Unlimited',
          aurix_ultra: 'Unlimited',
          aurix_ultra_pro: 'Unlimited',
          aurix_enterprise: 'Enterprise Retention Policy',
          aurix_education: 'Institutional Archive',
          aurix_student: 'Extended (180 Days)',
          aurix_developer: 'API Request Logs',
        },
      },
      {
        feature: 'File Uploads',
        values: {
          aurix_free: 'Limited (10 MB)',
          aurix_plus: 'Included (50 MB)',
          aurix_pro: 'Included (250 MB)',
          aurix_ultra: 'Included (1 GB)',
          aurix_ultra_pro: 'Included (5 GB)',
          aurix_enterprise: 'Included (25 GB+)',
          aurix_education: 'Included (10 GB)',
          aurix_student: 'Included (100 MB)',
          aurix_developer: 'Included (500 MB)',
        },
      },
      {
        feature: 'Document Analysis',
        values: {
          aurix_free: 'Basic',
          aurix_plus: 'Standard',
          aurix_pro: 'Advanced AST Analysis',
          aurix_ultra: 'Deep Semantic Synthesis',
          aurix_ultra_pro: 'Unrestricted Full-Corpus',
          aurix_enterprise: 'Enterprise Knowledge Mesh',
          aurix_education: 'Academic Research Analysis',
          aurix_student: 'Coursework & Paper Analysis',
          aurix_developer: 'API Batch Analysis',
        },
      },
      {
        feature: 'Research Tools',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Limited',
          aurix_pro: 'Included',
          aurix_ultra: 'Advanced Deep Research',
          aurix_ultra_pro: 'Flagship Autonomous Research',
          aurix_enterprise: 'Enterprise Intelligence Swarm',
          aurix_education: 'Academic Paper & Citation Tools',
          aurix_student: 'Study & Thesis Research',
          aurix_developer: 'Programmatic Research API',
        },
      },
      {
        feature: 'Coding Assistance',
        values: {
          aurix_free: 'Limited',
          aurix_plus: 'Standard',
          aurix_pro: 'Advanced Multi-File Editing',
          aurix_ultra: 'Full-Stack Architecture',
          aurix_ultra_pro: 'Full-Stack Autonomous Engine',
          aurix_enterprise: 'Secure Enterprise Codebase',
          aurix_education: 'Computer Science Curriculum Help',
          aurix_student: 'Homework & Debugging Assistance',
          aurix_developer: 'Full API Integration Suite',
        },
      },
      {
        feature: 'Advanced Reasoning',
        values: {
          aurix_free: 'Limited',
          aurix_plus: 'Standard',
          aurix_pro: 'QUANTA & SPECTRA Models',
          aurix_ultra: 'Swarm Consensus Engine',
          aurix_ultra_pro: 'APEX Frontier Reasoning',
          aurix_enterprise: 'Custom Multi-Cluster Reasoning',
          aurix_education: 'Academic Reasoning Tiers',
          aurix_student: 'STEM & Math Reasoning',
          aurix_developer: 'Configurable via Model Gateway',
        },
      },
      {
        feature: 'Multimodal Capabilities',
        values: {
          aurix_free: 'Text only',
          aurix_plus: 'Image & Voice',
          aurix_pro: 'Vision Grounding & Audio Studio',
          aurix_ultra: 'Studio Video & 3D Simulation',
          aurix_ultra_pro: 'Unrestricted Omnimodal Suite',
          aurix_enterprise: 'Enterprise Multimodal Gateway',
          aurix_education: 'Educational Multimodal Tools',
          aurix_student: 'Image & Audio Assistance',
          aurix_developer: 'Multimodal Endpoints',
        },
      },
    ],
  },
  {
    category: 'AGENTS',
    rows: [
      {
        feature: 'Basic Agents',
        values: {
          aurix_free: '2 / Day',
          aurix_plus: '10 / Day',
          aurix_pro: '50 / Day',
          aurix_ultra: '200 / Day',
          aurix_ultra_pro: '1,000 / Day',
          aurix_enterprise: 'Custom Allocation',
          aurix_education: 'Department Pool',
          aurix_student: '15 / Day',
          aurix_developer: 'Metered API Execution',
        },
      },
      {
        feature: 'Advanced Agent Workflows',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Limited',
          aurix_pro: 'Included',
          aurix_ultra: 'Swarm Consensus',
          aurix_ultra_pro: 'APEX Autonomous Swarm',
          aurix_enterprise: 'Enterprise Orchestration',
          aurix_education: 'Academic Research Swarms',
          aurix_student: 'Course Project Agents',
          aurix_developer: 'API Agent Triggers',
        },
      },
      {
        feature: 'Background Execution',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Limited (1 active)',
          aurix_ultra: 'Included (5 concurrent)',
          aurix_ultra_pro: 'Included (20 concurrent)',
          aurix_enterprise: 'Enterprise Concurrency Slots',
          aurix_education: 'Institutional Queue',
          aurix_student: 'Not included',
          aurix_developer: 'Async Webhook Execution',
        },
      },
      {
        feature: 'Custom Agent Configuration',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Limited',
          aurix_pro: 'Included',
          aurix_ultra: 'Included',
          aurix_ultra_pro: 'Advanced Tooling & DAGs',
          aurix_enterprise: 'Enterprise Agent Catalog',
          aurix_education: 'Faculty Configured Tools',
          aurix_student: 'Personal Custom Agents',
          aurix_developer: 'Code-Defined Custom Agents',
        },
      },
      {
        feature: 'Team Agent Management',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Limited',
          aurix_ultra_pro: 'Included',
          aurix_enterprise: 'Included (RBAC Gated)',
          aurix_education: 'Classroom Agent Policies',
          aurix_student: 'Not included',
          aurix_developer: 'API Workspace Scopes',
        },
      },
    ],
  },
  {
    category: 'DEVELOPMENT',
    rows: [
      {
        feature: 'API Access',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Included',
          aurix_ultra: 'Included',
          aurix_ultra_pro: 'Included',
          aurix_enterprise: 'Enterprise Dedicated',
          aurix_education: 'Approved Lab Access',
          aurix_student: 'Limited Trial',
          aurix_developer: 'Full Access',
        },
      },
      {
        feature: 'API Key Management',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Included (Authenticated)',
          aurix_ultra: 'Included (Authenticated)',
          aurix_ultra_pro: 'Included (Authenticated)',
          aurix_enterprise: 'Included (Org-Level Scopes)',
          aurix_education: 'Faculty Key Management',
          aurix_student: 'Limited Sandbox Key',
          aurix_developer: 'Included (Instant Revocation)',
        },
      },
      {
        feature: 'Model Selection',
        values: {
          aurix_free: 'ORIGIN 1.0',
          aurix_plus: 'ORIGIN, NOVA',
          aurix_pro: 'Up to GENESIS',
          aurix_ultra: 'Up to EPOCH',
          aurix_ultra_pro: 'Full Suite (APEX)',
          aurix_enterprise: 'Entire Catalog + Custom Weights',
          aurix_education: 'Academic Approved Set',
          aurix_student: 'ORIGIN, NOVA, QUANTA',
          aurix_developer: 'All Gateway Models',
        },
      },
      {
        feature: 'Streaming (SSE)',
        values: {
          aurix_free: 'Web only',
          aurix_plus: 'Web only',
          aurix_pro: 'Web & API',
          aurix_ultra: 'Web & API',
          aurix_ultra_pro: 'Web & High-Speed API',
          aurix_enterprise: 'Dedicated Streaming Gateway',
          aurix_education: 'Web & API',
          aurix_student: 'Web only',
          aurix_developer: 'SSE API Streaming',
        },
      },
      {
        feature: 'SDK Support',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Python & Node.js',
          aurix_ultra: 'Python & Node.js',
          aurix_ultra_pro: 'Full SDK Suite & Webhooks',
          aurix_enterprise: 'Custom Enterprise SDKs',
          aurix_education: 'Python & Node.js',
          aurix_student: 'Community SDKs',
          aurix_developer: 'Python, TypeScript, cURL',
        },
      },
      {
        feature: 'Usage Dashboard',
        values: {
          aurix_free: 'Basic Counter',
          aurix_plus: 'Monthly Usage Card',
          aurix_pro: 'Full Telemetry Dashboard',
          aurix_ultra: 'Detailed Analytics',
          aurix_ultra_pro: 'Real-Time Telemetry',
          aurix_enterprise: 'Organization Usage Analytics',
          aurix_education: 'Departmental Quota Dashboard',
          aurix_student: 'Student Usage Tracker',
          aurix_developer: 'Live Token & Latency Meter',
        },
      },
      {
        feature: 'Rate Limits',
        values: {
          aurix_free: 'Standard Web Cap',
          aurix_plus: 'Elevated Web Cap',
          aurix_pro: '60 RPM',
          aurix_ultra: '180 RPM',
          aurix_ultra_pro: '300 RPM',
          aurix_enterprise: '1,000+ RPM (Custom SLA)',
          aurix_education: '120 RPM Pool',
          aurix_student: '30 RPM',
          aurix_developer: '60 RPM (Scalable)',
        },
      },
      {
        feature: 'Project-Level Credentials',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Limited (1 project)',
          aurix_ultra: 'Included (5 projects)',
          aurix_ultra_pro: 'Included (20 projects)',
          aurix_enterprise: 'Unlimited Projects & RBAC',
          aurix_education: 'Classroom Project Keys',
          aurix_student: 'Not included',
          aurix_developer: 'Multi-Project Scopes',
        },
      },
    ],
  },
  {
    category: 'ENTERPRISE AND EDUCATION',
    rows: [
      {
        feature: 'Team Management',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Not included',
          aurix_ultra_pro: 'Limited (3 seats)',
          aurix_enterprise: 'Included (Unlimited)',
          aurix_education: 'Included (Faculty & Students)',
          aurix_student: 'Not included',
          aurix_developer: 'Not included',
        },
      },
      {
        feature: 'Administrative Controls',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Not included',
          aurix_ultra_pro: 'Not included',
          aurix_enterprise: 'Included (Full Governance)',
          aurix_education: 'Included (Institutional Admin)',
          aurix_student: 'Not included',
          aurix_developer: 'Project Admin',
        },
      },
      {
        feature: 'SSO (SAML / Okta / Azure AD)',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Not included',
          aurix_ultra_pro: 'Not included',
          aurix_enterprise: 'Included',
          aurix_education: 'Campus SSO Available',
          aurix_student: 'Not included',
          aurix_developer: 'Not included',
        },
      },
      {
        feature: 'Audit Logs (SHA-256 Chained)',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Personal Audit View',
          aurix_ultra: 'Personal Audit View',
          aurix_ultra_pro: 'Personal Audit View',
          aurix_enterprise: 'Full Immutable Compliance Trail',
          aurix_education: 'Campus Integrity Audit Trail',
          aurix_student: 'Not included',
          aurix_developer: 'API Audit Log',
        },
      },
      {
        feature: 'Institutional Management',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Not included',
          aurix_ultra_pro: 'Not included',
          aurix_enterprise: 'Multi-Org Hierarchy',
          aurix_education: 'Campus & Department Hierarchy',
          aurix_student: 'Not included',
          aurix_developer: 'Not included',
        },
      },
      {
        feature: 'Custom Deployment Options',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Not included',
          aurix_ultra_pro: 'Not included',
          aurix_enterprise: 'Private VPC & Sovereign Airgap',
          aurix_education: 'Campus On-Premise Available',
          aurix_student: 'Not included',
          aurix_developer: 'Not included',
        },
      },
      {
        feature: 'Organization-Level Usage Reports',
        values: {
          aurix_free: 'Not included',
          aurix_plus: 'Not included',
          aurix_pro: 'Not included',
          aurix_ultra: 'Not included',
          aurix_ultra_pro: 'Team Summary',
          aurix_enterprise: 'Included (CSV / SIEM Export)',
          aurix_education: 'Included (Dean & Department Export)',
          aurix_student: 'Not included',
          aurix_developer: 'Developer Quota Reports',
        },
      },
    ],
  },
  {
    category: 'ACCOUNT',
    rows: [
      {
        feature: 'Personal Workspace',
        values: {
          aurix_free: 'Included',
          aurix_plus: 'Included',
          aurix_pro: 'Included',
          aurix_ultra: 'Included',
          aurix_ultra_pro: 'Included',
          aurix_enterprise: 'Included',
          aurix_education: 'Included',
          aurix_student: 'Included',
          aurix_developer: 'Developer Workspace',
        },
      },
      {
        feature: 'Project Limits',
        values: {
          aurix_free: '3 Projects',
          aurix_plus: '10 Projects',
          aurix_pro: '50 Projects',
          aurix_ultra: 'Unlimited',
          aurix_ultra_pro: 'Unlimited',
          aurix_enterprise: 'Unlimited Org Projects',
          aurix_education: 'Unlimited Course Projects',
          aurix_student: '15 Projects',
          aurix_developer: 'Unlimited API Projects',
        },
      },
      {
        feature: 'Storage Allowances',
        values: {
          aurix_free: '10 MB',
          aurix_plus: '50 MB',
          aurix_pro: '250 MB',
          aurix_ultra: '1 GB',
          aurix_ultra_pro: '5 GB',
          aurix_enterprise: '25 GB+ Configurable',
          aurix_education: '10 GB per Department',
          aurix_student: '100 MB',
          aurix_developer: '500 MB',
        },
      },
      {
        feature: 'Support Options',
        values: {
          aurix_free: 'Community',
          aurix_plus: 'Email Support',
          aurix_pro: 'Priority Email',
          aurix_ultra: 'Priority Technical Support',
          aurix_ultra_pro: '24/7 Dedicated Support',
          aurix_enterprise: 'Dedicated TAM & 99.99% SLA',
          aurix_education: 'Institutional Academic TAM',
          aurix_student: 'Student Support Desk',
          aurix_developer: 'Developer Support',
        },
      },
      {
        feature: 'Eligibility Requirements',
        values: {
          aurix_free: 'Open to All',
          aurix_plus: 'Open to All',
          aurix_pro: 'Open to All',
          aurix_ultra: 'Open to All',
          aurix_ultra_pro: 'Open to All',
          aurix_enterprise: 'Enterprise Contract Required',
          aurix_education: 'Accredited Institution Verification',
          aurix_student: 'Active Student Email (.edu)',
          aurix_developer: 'Developer Account Required',
        },
      },
    ],
  },
];
