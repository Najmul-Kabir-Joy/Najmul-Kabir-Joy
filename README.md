# Md. Najmul Kabir

**Full-Stack AI Product Engineer** · Dhaka, Bangladesh

I have 5+ years of software engineering experience building SaaS and enterprise applications. My foundation is frontend architecture with React and TypeScript, and I work across APIs, data, integrations, and deployment to ship complete products. Today I focus on conversational and voice AI that turns customer conversations into finished work, like a booked appointment or a confirmed order.

[LinkedIn](https://www.linkedin.com/in/najmul-kabir-116aa2159/) · [My AI Receptionist](https://nela-ai-receptionist.vercel.app) · [RelayOps](https://relayops-web.vercel.app)

## Experience

- **Software Engineer, SuperAnnotate AI** (current). I contribute to SME Careers, an AI-powered recruitment and workforce automation platform.
- **UJET.CX** (previous). I worked on enterprise cloud contact-center products.

Across both: SaaS development, frontend architecture, micro-frontends, reusable components, API integrations, automated testing, and end-to-end feature delivery.

## What I'm building

### My AI Receptionist

A voice AI receptionist for appointment-based businesses. It answers calls, answers questions about the business, and books, reschedules, or cancels appointments in Google Calendar. Owners manage business details and review calls in a dashboard.

- Real-time voice pipeline (speech-to-text, LLM, text-to-speech) on LiveKit, reachable by phone over SIP or from the browser.
- The model acts through tools but cannot change data alone: every booking change needs the caller's confirmation, and idempotent calendar writes prevent double-booking.
- Multi-tenant workspaces enforced with Postgres row-level security and covered by database tests.

**Stack:** TypeScript, Python, Next.js, React, Tailwind CSS, LiveKit Agents, OpenAI, Deepgram, ElevenLabs, Supabase, Google Calendar API, Vercel<br>
**Status:** Working product with a public browser call demo; early access is open.<br>
**See it:** [nela-ai-receptionist.vercel.app](https://nela-ai-receptionist.vercel.app)

### RelayOps

An AI customer operations platform for small businesses, starting with Bangladeshi social-commerce sellers on Facebook. Their customers ask about products and delivery in Messenger, in Bangla, English, or Banglish, and orders get lost in chat threads. RelayOps answers those messages, captures structured orders, and hands conversations to staff when a person is needed.

- Reliable Messenger processing: duplicate-safe webhook intake and a worker that replies in order per conversation, with retries and a failed-message queue.
- The AI proposes and the server decides: the API re-checks prices, stock, and order details before confirming an order.
- Product identification from customer photos: low-cost matching runs first, and a vision model only re-ranks a short list.

**Stack:** TypeScript, Next.js, Tailwind CSS, Express, Prisma, PostgreSQL, Supabase, OpenAI, Gemini, Docker, Vitest, Playwright<br>
**Status:** Messenger is the first channel, in a restricted release while Meta app review and merchant onboarding are completed. WhatsApp, Instagram, and web chat are planned.<br>
**See it:** [relayops-web.vercel.app](https://relayops-web.vercel.app)

### Also exploring

[**Muskil Aasan**](https://github.com/Najmul-Kabir-Joy/muskil-aasan-mobile): a React Native and Expo prototype of a micro-job marketplace for Dhaka. The interface uses mock data; there is no backend yet.

## Engineering focus

- **Frontend:** product interfaces in React and Next.js, component systems, and micro-frontends.
- **Across the stack:** Node.js APIs, PostgreSQL data models, auth and multi-tenancy, and third-party integrations.
- **Applied AI:** LLM tool calling, real-time voice, image understanding, and human handoff, with business rules enforced on the server.

**Technologies**

- **Languages:** TypeScript, JavaScript, Python
- **Frontend:** React, Next.js, Tailwind CSS, Zustand
- **Backend and data:** Node.js, Express, PostgreSQL, Supabase, Prisma
- **AI and voice:** OpenAI, Gemini, LiveKit, Deepgram, ElevenLabs
- **Testing and delivery:** Jest, Vitest, Cypress, Playwright, GitHub Actions, Docker, Vercel

## Get in touch

I'm interested in remote full-stack, product engineering, and applied AI roles. The best way to reach me is [LinkedIn](https://www.linkedin.com/in/najmul-kabir-116aa2159/).
