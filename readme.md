# ArmRace
<div>
  <img src="https://img.shields.io/badge/Razorpay-02042B?style=for-the-badge&logo=razorpay&logoColor=3395FF">
  <img src="https://img.shields.io/badge/Supabase-181818?style=for-the-badge&logo=supabase&logoColor=white" />
<img src="https://img.shields.io/badge/fastapi-109989?style=for-the-badge&logo=FASTAPI&logoColor=white" />
<img src="https://img.shields.io/badge/langgraph-1C3C3C?style=for-the-badge&logo=langgraph&logoColor=white" />
<img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=Pydantic&logoColor=white" />
<img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" />

</div>


**An autonomous, self-learning payment recovery system.**
Built for Razorpay AI Buildathon 2026 — Track 3: AI Revenue Recovery.

The name, if you were wondering (or not) is a pun (yea I'm gonna explain anyway). In a multi-armed bandit, each option you can try is called an "arm." ArmRace runs a real race between three arms — Email, SMS, and Voice — to see which one actually wins back a failed payment. The system watches the race and bets smarter as it learns.

<img width="1585" height="858" alt="image" src="https://github.com/user-attachments/assets/4f4ddca1-373d-4f98-bb56-219c6f6bb6ef" />


---

## The problem :0

Subscription businesses lose real revenue every month to failed payments. A card expires. A bank blocks a transaction. A UPI mandate hits its limit. The payment fails, and if nobody follows up well, that customer just quietly leaves.

Most recovery tools send the same generic email to everyone. That's not smart. A busy 25-year-old might respond to an SMS in seconds. An older loyal customer might trust a phone call more than a text. Nobody is testing this systematically — they're guessing.

ArmRace doesn't guess. It runs all three channels, watches what actually works for each type of customer, and shifts its strategy live, in the middle of a batch of recoveries, based on real outcomes.

---

## What ArmRace actually does, step by step

Picture a failed payment moving through a pipeline of specialists, left to right:

1. **Ingestor** — picks up a failed payment case.
2. **Segmenter** — looks at the customer's bill size and how long they've been subscribed, and puts them in one of four buckets (e.g. "high value, loyal customer").
3. **Strategist** — the brain. Decides which channel to try: Email, SMS, or Voice. It picks based on what has worked best *so far* for this exact type of customer.
4. **Compliance** — a strict gatekeeper. Checks: has this customer already been contacted 3 times? Did they opt out? Is it the middle of the night? If any of these are true, the case stops here. No exceptions, no matter what any other part of the system thinks.
5. **Channel agent** (Email / SMS / Voice) — writes an actual message, in the right tone for that channel, and attaches a real razorpay payment link.
6. **Verifier** — checks if the payment actually went through.
7. **Feedback** — the outcome (recovered or not) goes back to the Strategist, who updates its beliefs about that channel for that customer segment.

Step 7 is the whole point. The system gets smarter with every single case it processes, live, during one run — not after a quarterly report.

<img width="1412" height="1040" alt="image" src="https://github.com/user-attachments/assets/fd3a3d7d-4d0c-4dbe-9da0-db83bcae825a" />

---

## The core idea: a "bandit" that learns which channel wins
### The intuition

Imagine you have three coins — Email, SMS, Voice. Each coin has a hidden, unknown chance of landing "heads" (meaning: the customer paid). You don't know the odds. You want to find the best coin as fast as possible, while still making money along the way.

If you only ever flip your favorite coin, you might be stuck with a bad one forever. If you flip all three equally forever, you waste effort on bad coins even after you've figured out which one is best. You need a method that tries everything early, then leans harder into whatever is actually winning. That is in bandit terms, finding the right balance between *exploration* and *exploitation*.

We apply a method called **Thompson Sampling**, and it works like this:

1. Start by assuming every channel has a 50/50 chance of working. We know nothing yet.
2. Every time a channel is used, remember whether it worked or not.
3. Before choosing a channel for the next customer, take a *random guess* at each channel's true success rate, based on everything seen so far. A channel tried often and successfully will have a confident, narrow guess. A channel barely tried will have a wide, uncertain guess — meaning it can still get picked and given a fair shot.
4. Pick whichever channel's random guess came out highest.

This naturally balances two things at once: trying new options (exploration) and betting on proven winners (exploitation) — without us ever having to hand-tune when to switch from one to the other.

### A numeric walk-through

Say Voice has secretly (unknown to the system) a 72% chance of recovering payment for loyal, high-value customers, while Email only has 35% and SMS has 40%.

At the start, the system has no idea. It tries all three roughly equally. After a few dozen tries:

- Voice has been tried 20 times, worked 14 times → the system's confidence narrows around "Voice works about 70% of the time here."
- Email has been tried 20 times, worked 7 times → confidence narrows around "Email works about 35% of the time here."

From this point on, Voice will win the random draw almost every time for this customer type — not because I told it to, but because the numbers earned it.

I actually proved this works, not just claimed it. I ran 200 simulated cases per segment and checked whether the bandit's final belief matched the real hidden truth:

| Segment | True best channel | Bandit's discovered best | Bandit's estimated success rate |
|---|---|---|---|
| High value, loyal | Voice | Voice | 75.7% (true: 72%) |
| High value, new | Email | Email | 56.2% (true: 55%) |
| Low value, loyal | Email | Email | 55.3% (true: 60%) |
| Low value, new | SMS | SMS | 60.1% (true: 62%) |

4 out of 4 segments, correctly discovered, using only outcome feedback — never given the real numbers directly.


## Compliance: the part that can't be talked out of anything

One agent has veto power over everyone else: Compliance. It checks three things, and it's plain, boring, deterministic Python — deliberately not an AI model:

1. Has this customer opted out? → blocked, permanently, for this case.
2. Have I already contacted them 3 times? → blocked, permanently.
3. Is it currently quiet hours (9 PM–8 AM IST)? → held, temporarily. Try again outside this window.

Why not let an AI model make this decision? Because a language model can be persuaded, confused, or prompted around. A hard rule in code can't be talked into ignoring an opt-out. For anything touching real money and real customer consent, the boring, predictable option is the responsible one.

---

## Every agent, in one line each

| Agent | What it does | Powered by |
|---|---|---|
| Ingestor | Loads a batch of failed-payment cases | Plain code |
| Segmenter | Buckets a customer by bill size + tenure | Plain code (a lookup) |
| Strategist | Picks the channel most likely to recover this case | Thompson Sampling (math, not AI) |
| Compliance | Vetoes anything that breaks the rules | Plain code (deliberately not AI) |
| Email agent | Writes a formal, detailed recovery email | Groq (`openai/gpt-oss-120b`) |
| SMS agent | Writes a short, urgent text message | Groq |
| Voice agent | Writes a warm, spoken Hindi script + generates real audio | Groq + gTTS |
| Verifier | Checks whether the payment actually succeeded | Real Razorpay API call, or a simulated outcome for batch volume |
| Promise-to-Pay Tracker | Detects "I'll pay tomorrow"-style replies | Groq (built and tested standalone — see note below) |

---

## Honest scope decisions

**Real Razorpay links are capped per batch, and eventually ran out entirely.**
Razorpay's test mode allows a maximum of 30 payment links per business account, total, forever (unless you contact their support). I hit this limit during development after creating and testing many real links. The system still works — it falls back to a placeholder link for any case beyond the cap or after the account limit is reached — but a full 150-case batch does not create 150 real payment links. I verified real integration extensively before hitting the cap; screenshots of real, working `rzp.io` links created during development are included as evidence.

**Outcomes are simulated for the bulk of the batch, using a hidden probability model.**
Waiting days for real customers to click a real link and pay wasn't possible in three days. So I built a hidden "ground truth" probability of recovery for every (segment, channel) pair, used only by a simulation function — never seen by the Strategist. This is what let us *prove* the bandit converges to the right answer (see the numeric table above), rather than just claim it does. The Verifier agent also has a fully real code path that checks actual Razorpay payment status, used for the handful of real links I created and manually paid during testing.

**The Promise-to-Pay Tracker isn't wired into the live batch pipeline.**
It's a fully built, independently tested agent that detects payment promises in a customer's reply (like "I'll pay tomorrow"). But it needs an actual inbound reply to react to, which only makes sense on a real webhook — not in a one-way outbound batch over synthetic data. In a production version, this would sit behind a `/webhook/reply` endpoint.

**Quiet hours use a pinned reference time for demo batches, not the literal current clock.**
The Compliance check for quiet hours (11 PM–8 AM IST) is real and fully working — but if left to check the actual wall-clock time, a demo run late at night would have every single case blocked, which looks broken even though it's technically correct. 

---

## Tech stack

- **Backend:** Python, FastAPI, Pydantic v2
- **Orchestration:** LangGraph
- **AI:** Groq API, model `openai/gpt-oss-120b`
- **Voice:** gTTS (Hindi text-to-speech)
- **Payments:** Razorpay Python SDK, test mode — Payment Links + status checks
- **Database:** PostgreSQL, hosted on Supabase
- **Frontend:** React, Vite, Tailwind CSS v4, Recharts
- **Hosting:** Render (backend), Vercel (frontend)

---

## Running it locally

### Backend

```bash
cd armrace
pip install -r requirements.txt

# set environment variables
export GROQ_API_KEY="your_groq_key"
export RAZORPAY_KEY_ID="your_razorpay_test_key_id"
export RAZORPAY_KEY_SECRET="your_razorpay_test_key_secret"
export DATABASE_URL="your_supabase_postgres_connection_string"

python generate_data.py          # creates synthetic_cases.json
python -m uvicorn main:app --reload
```

### Frontend

```bash
cd armrace/frontend
npm install
npm run dev
```

Open the printed local URL. Make sure the backend is running first — the frontend talks to it directly at `http://127.0.0.1:8000`.

---

## API endpoints

| Endpoint | Method | What it does |
|---|---|---|
| `/run-batch` | POST | Starts a batch run in the background |
| `/status` | GET | Current run progress |
| `/bandit-state` | GET | Live Strategist beliefs, per segment and channel |
| `/metrics` | GET | Headline numbers — ₹ recovered, recovery rate, violations |
| `/audit-log` | GET | Full trail for the current run (in-memory) |
| `/audit-log/history` | GET | Full trail across all runs, ever (from Postgres) |

---

## What up next for ArmRace:

- A shared contextual bandit that generalizes across segments (LinUCB or similar)
- Wire the Promise-to-Pay Tracker into a real inbound webhook
- Real waiting-period verification instead of simulated outcomes, for a longer-running deployment
- WebSocket streaming instead of polling, once the extra complexity is worth it

---

## Resources that helped along the way (and I genuinely enjoyed consuming)

- An introduction to Multi Armed Bandits - https://www.youtube.com/watch?v=FgmMK6RPU1c&list=PLmofwKVg1Zm3i9r7A9XGg1KGikg-W9HeU&index=3
- Getting comfortable with AI Agents - https://codesignal.com/learn/paths/building-ai-agents-with-custom-tools
- Thompson Sampling for dummies - https://www.youtube.com/watch?v=Zgwfw3bzSmQ&t=514s

---

Built solo with <3 for the Razorpay AI Buildathon 2026, Track 3: AI Revenue Recovery. Looking forward to the $$$
