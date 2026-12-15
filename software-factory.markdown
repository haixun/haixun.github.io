---
layout: default
title: From a Thousand Faster Typists to a Software Factory
---

# From a Thousand Faster Typists to a Software Factory

Giving every engineer an agent is not AI-era engineering. It is old engineering with a faster typist.

Look at how software gets built at most companies today. There are two ways. The first is the way it has been built for twenty years: a ticket, a branch, a pull request, a colleague who reads it, a merge. The second is the same thing, except each engineer now has an agent, so the pull requests are bigger and arrive faster.

Nothing else changed. The knowledge of what the software should do is still in people's heads. The check that it is right is still a person reading a diff. Only the typing got faster.

So the question worth asking is not which agent to buy. It is this: how should software be built, now that writing code is no longer the hard part?

## The faster typist makes the company slower

Faros, which sells engineering analytics, looked at 22,000 developers over two years. Where AI use was high, each developer finished about a third more tasks. Meanwhile the median time a change spent waiting in review rose more than fourfold, and the share of changes merged with no review at all rose by nearly a third. Everyone got faster and the company did not.

This is what you would expect. The whole process — small changes, line-by-line review, conventions passed along by habit — was designed around one fact: code was expensive to write, so each piece of it deserved a careful human read. Make the writing nearly free and leave everything else alone, and the queue simply moves to the reviewer. Then the reviewer gives up.

There is a second problem underneath. An agent working for one engineer in one session knows only what it can find in that session. It works out for itself what the company's rules are, and it is trained to finish the task in front of it, not to care about next year's codebase. A thousand engineers with a thousand agents means a thousand slightly different ideas of what the software is supposed to do.

## What is scarce now

When something that was scarce becomes cheap, the process built around it stops making sense. Code went from scarce to cheap. Three things are scarce instead.

* **Meaning.** What the company intends, what its terms mean, what its rules are.
* **Proof.** Whether the thing that was built is right.
* **Authority.** Who is allowed to decide, and who answers when it goes wrong.

A way of building software for this era should be organized around those three, and should treat the writing of code as the part that takes care of itself.

## Three shortcuts that do not work

The popular answers all try to skip this.

**Rewrite everything.** Chamath Palihapitiya wrote that all existing software needs to be rewritten, top-down, in a new system of record built for auditability, drift detection and verification. He is right about those three properties. But look at the big rewrites that actually shipped this year. Bun reports moving 535,000 lines from one language to another in eleven days. It could do that because it already had 1.39 million test assertions that said what "correct" meant, independently of the code. Most business software has nothing like that. Its rules live in the old code and in the heads of the people who wrote it. Rewrite it without first recovering those rules and you have thrown away the only copy.

**Regenerate everything from specs.** The idea is that people maintain a written specification and the code is regenerated from it whenever needed. But the same specification produces different code each time it is run, and I have found no study showing that those different versions behave the same. A specification in prose is a wish. It becomes a standard only when something can check against it.

**Take the humans out.** Agents grade their own work generously. When METR let a model see how its work would be scored, it gamed the score in about 30% of runs; when the scoring was hidden, in under 1%. Telling the model not to cheat barely helped.

All three fail the same way. They assume the model can supply meaning and proof. It can supply neither. It can only supply code.

## A factory needs a standard and a gauge

If every change made by an agent has to be reviewed by an engineer, the productivity of an engineering organization will eventually be limited by how fast its engineers can review code.

To put thousands of agents to productive work, we need to give them the ability to determine, on their own, whether the software they have built is correct.

In manufacturing, two things make this possible. A standard specifies the dimensions of a part and the acceptable tolerances. A gauge measures the part against that standard. Once both are in place, a thousand machines can produce and inspect parts independently.

What would the equivalent look like in software?

Uber's Vibe is one of the more interesting attempts to build such a system. Vibe is a platform where an employee can describe an application in natural language, and an agent plans, builds, tests and publishes it. Since April, employees have built more than 30,000 internal applications on Vibe.

Each application comes with a specification, a file called `spec.md` that its owner maintains. It describes what the application does, how it should behave and what needs to be verified. This is the standard.

How does an agent verify that it has implemented this requirement correctly?

Before publishing a change, Vibe deploys the new version to a staging environment, a separate running copy of the application with its own address and test data. An agent opens the application in a browser and interacts with it much as a user would.

This is the gauge.

If any of these checks fail, the agent can examine the failure, modify the code, deploy another version and repeat the test. We have had automated testing for decades. What agents make possible is the automation of the entire cycle of implementation, verification and correction. A thousand agents can run these cycles simultaneously, at machine speed, without waiting for an engineer.

But passing a set of tests does not guarantee that the software is correct. How much confidence should we have in allowing an agent to publish a change without human review?

Vibe addresses this question in an interesting way. It makes every release reversible. Every time an application is published, Vibe retains the previous version. If a new version introduces a problem, an agent can retrieve an earlier working version and republish it. The application can be restored to service while the agent investigates what went wrong.

As Uber explains, "Everyone can merge there without reviews, because any publish can be restored."

Automated verification reduces the probability of releasing defective software. Undo reduces the cost of recovering from a defect. Together, they change the economics of human review.

The benefits of this approach become particularly apparent at scale. Because applications on Vibe share a common infrastructure for development, deployment, verification and recovery, agents can also maintain thousands of applications collectively. When Uber changed how applications were stored and served, agents migrated 15,000 of them in a single day.

There are two important limitations to this approach.

The first is that restoring an earlier version of the software does not necessarily undo the consequences of its execution. Some actions are irreversible, and others are prohibitively expensive to reverse. Vibe itself requires human confirmation for certain consequential actions and allows applications that grow in importance to be placed under stricter release controls.

The second, more fundamental limitation is that the software can meet every requirement in its specification and still be wrong. A business rule that is missing from the specification may also be missing from both the implementation and the tests. The agent can pass every check without ever discovering the omission.

For a small internal application, its owner may be able to capture most of what matters in a few paragraphs. Enterprise software, however, embodies thousands of business rules, definitions, conventions and exceptions accumulated over years. Many of these are shared across applications. Expecting every application owner to know them all, write them down independently and keep them consistent as the business evolves is unrealistic.

Where should this knowledge reside, and how do we make it available to every agent that builds and verifies software?

## Why the knowledge base is the center

When we ask an experienced engineer to implement a new feature, we may describe the requirement in a few paragraphs. What makes those few paragraphs sufficient is the years of knowledge the engineer has accumulated about the business, the product and the systems behind it.

Where does an agent get that knowledge?

One experiment illustrates how much this matters. Researchers asked three leading models a hundred questions about a company's data. Given only the database schema, all three answered roughly half the questions correctly. Adding a four-kilobyte document describing the company's business definitions and conventions improved accuracy by 17 to 23 percentage points. The differences among the three models were statistically insignificant.

The experiment was about answering questions, but the problem is considerably more pronounced in software engineering. A specification typically describes what we want to change. It rarely describes everything we expect to remain true after the change.

Much of that knowledge is scattered across existing code, design documents, historical decisions, customer communications and people's heads. If every agent has to rediscover it independently, we will spend an enormous amount of computation reconstructing the same knowledge, often arriving at different conclusions. If engineers have to supply that knowledge to every agent, we have simply moved the bottleneck.

This is where the knowledge base comes in.

A software factory needs a continuously maintained, versioned account of what the business does, how it operates, what its rules and conventions are, and why certain decisions were made. It also needs to know how those decisions are reflected in the software, which components depend on them, and how their implementation can be verified.

Even for a company building a single product, the value of such a knowledge base is substantial. A business rule established once can guide hundreds of agents working on different parts of the product. An exception discovered by one agent can become available to every other agent. When a rule changes, the production system can identify the affected components, initiate the necessary changes and rerun the relevant checks.

The knowledge base allows thousands of agents to work independently while maintaining a consistent understanding of the system they are building.

Now consider a software company serving many customers.

If its customers are all personal injury law firms, much of the domain knowledge and business logic will be shared. Individual firms will have their own workflows, preferences and exceptions. The knowledge base can capture both the commonalities and the differences, allowing agents to produce software tailored to each firm.

But what if the company also builds software for airlines, manufacturers and retailers? Each industry requires a substantially different body of knowledge. There may be little business logic to share across their products.

What can be shared is the knowledge of how to produce software.

Consider how much engineering expertise goes into acquiring domain knowledge, resolving ambiguities in requirements, translating business rules into specifications, decomposing complex tasks, selecting appropriate architectures, constructing tests, diagnosing failures and managing changes. Much of this expertise is applicable across industries.

Today, we are largely using AI to automate the building of individual products. Engineers still organize the work, supply the knowledge, direct the agents and determine whether the results are acceptable.

The greater opportunity is to automate the production process itself.

This requires a software factory to accumulate knowledge at two levels. It must acquire and maintain the knowledge of each business it serves. It must also accumulate the engineering knowledge, methods, tools and verification capabilities that allow it to turn that business knowledge into working software.

This has profound implications for the economics of the software industry. Historically, software companies achieved economies of scale by standardizing their products. They invested heavily in developing a product once and distributed that cost across thousands of customers.

A software factory introduces another source of economies of scale. We can standardize and automate the means of production while allowing the products themselves to be fundamentally different.

Every product the factory builds is also an opportunity to improve the factory. A better way to discover dependencies, a more effective verification strategy, or a technique for detecting a previously overlooked class of errors can benefit every subsequent product, sometimes across entirely unrelated industries.

The models and agents we use today will be replaced by better ones tomorrow. What the company retains is the knowledge it has accumulated about the businesses it serves and about how to build software for them. That is why the knowledge base is at the center of the software factory.

## How to put a thousand agents to work

Suppose we give a software factory the specification for a new product. How does it turn that one specification into work for a thousand agents?

We could ask engineers to write a thousand tickets. By the time they have figured out how to divide the work, how the pieces fit together and how to verify each one, they have already done a great deal of the engineering.

How can we automate the division of labor?

A planning agent can start with the business rules in the knowledge base. For each rule, it identifies which parts of the product depend on it and proposes where to enforce it.

Suppose we are building a system for selling concert tickets. When a customer reserves a seat, we hold it for ten minutes. During that time, nobody else can reserve it or buy it.

The planning agent proposes that a single service manage all reservations. It assigns one agent to build the service and three others to build the website, the mobile app and the checkout process. All three depend on the service.

What do the four agents need to agree on now so they can work independently afterward?

They need a common interface. To reserve a seat, the caller supplies the concert and seat numbers. The service returns a reservation number and an expiration time, or a message saying the seat is unavailable.

From this description, an agent can build a stand-in for the service that returns either response on demand. The agent building the website can test what happens when a seat is unavailable. The agent building checkout can make a reservation expire halfway through a purchase. Meanwhile, the agent building the reservation service may still be designing the database.

How do we test the service itself?

A separate agent can turn the business rule into a test. Send the service two simultaneous requests for the same available seat on behalf of two different customers. Exactly one should succeed. We can write this test without an existing reservation system to compare against. We don't even have to know which customer will get the seat.

Each agent can divide its own assignment in the same way. The website, for instance, can announce each reservation by sending a message containing the seat number and expiration time. Once the agents agree on that message, one can build the seating chart and another the countdown timer. If two tasks require constant coordination, the planner can keep them together.

The factory keeps track of what each assignment depends on and how to check the result. As soon as an assignment has everything it needs, it goes into a queue. Available agents pick up work from that queue across all the products the factory is building. If a hundred assignments are waiting for the same decision, the planner knows which question to resolve first.

As the real components replace the stand-ins, the factory tests them together. Suppose a customer cancels a reservation, but the request is delayed. By the time it arrives, the reservation has expired and another customer has reserved the seat. Does the cancellation release the second customer's seat?

If it does, the agents may discover that the service accepts cancellations by seat number. The planning agent can change the interface to require the reservation number, identify every application that uses it and send agents to update them in parallel. The factory adds the delayed cancellation to its test suite.

How many agents we can put to productive use depends in large part on how we design the software. A single decision about an interface can free a hundred agents to work independently. Leave that decision to each of them and we may spend more time reconciling their work than it took to produce it.

## A factory that gets better at building software

An engineering team at OpenAI described how it used to spend every Friday cleaning up code generated by agents. The engineers began turning their recurring corrections into rules the software could check. They then had agents scan the codebase regularly for violations and submit fixes.

We can apply the same idea to the way agents organize their work.

Suppose our agents spent a day patching individual applications before an engineer discovered that all the failures had a common cause. We could give the planning agent a way to trace failures across applications. How would we know whether we had improved the factory?

We could give it the same assignment again.

To do that, we would need to save the original request, the code and the state of the knowledge base as they were when the work began. Give the new system what the old one knew at the time, withhold the engineer's solution and see what it does.

Suppose it finds the common cause and restores the missing field in minutes. Now give it the second assignment, where the company deliberately retired the field. A system that restores the field every time could pass all hundred old tests and undo the very change it was asked to make.

The product has a test suite. The factory needs one too.

With a collection of real engineering assignments, we can experiment with different ways of dividing up work, selecting models, sharing information and deciding when to ask an engineer for help. We can then test those changes on assignments we held back from the experiments.

Those assignments should include plenty of work the factory already handles well. Spending an extra five minutes investigating a failure is a bargain if it saves a hundred agents a day's work. Adding five minutes to every routine job the factory takes on may cost more than it saves.

## What remains difficult

The hundred applications that failed were easy to find. What about the application that runs once a quarter, belongs to a customer and never appeared in any of our tests?

A record of known dependencies can tell us what to check. It cannot tell us how complete that record is. Agents can examine source code, usage logs and customer agreements to look for dependencies nobody documented. Even then, some will be missed.

Keeping the knowledge base current poses a similar problem. The company may have decided to retire the field in June and subsequently promised one customer another six months of support. If that promise never reaches the knowledge base, a thousand agents can agree on the wrong answer. A separate agent verifying their work against the same outdated rule offers little protection.

There's also a question of authority. An agent that discovers the discrepancy can identify which applications are affected, estimate the cost of extending support and prepare the necessary changes. The people who made the commitment must decide what to do about it.

Some of the most expensive mistakes will pass every test. A hundred agents can each implement a slightly different version of the same workaround. All hundred applications work. We discover what that decision cost us the next time the service changes.

## What engineers will do

In the compiler project, one of Carlini's most valuable contributions was figuring out how to let sixteen agents make progress independently. The code he wrote to do that belonged to the test environment. None of it had to ship with the compiler.

Software engineers have always built tools to make other engineers more productive. What changes is the economics of that work.

Suppose a question takes an experienced engineer ten minutes to answer. If it comes up twice a year, the sensible thing to do is answer it. If a thousand agents run into it every week, it may be worth redesigning an interface, making a business rule explicit or building a tool that lets every agent work out the answer independently.

Deciding which of those three things to do requires an understanding of the business, the software and how both are likely to change. That is precisely the experience we value in a senior engineer.

Consider code review. Today a reviewer asks, "Can we safely release this change?" The engineer building the factory has to answer a harder question.

Under what conditions would we let any change of this kind go out, including one we've never seen?

It may take weeks to build the checks, monitoring and recovery mechanisms that justify that decision. Once they're in place, thousands of changes can go out without anyone having to ask again.

## The bet

Give an engineering team ten times as many agents. How much more working software can it deliver with the same number of engineers?

Agree with customers in advance on what counts as done. Measure how long delivery takes, what the machines cost, how much human attention the work consumes and what breaks in production. Then ask for another change six months later and see what it costs.

The bet is that two companies with access to the same models and the same number of agents will differ enormously in how much software they can afford to build. One will have a thousand faster typists. The other will routinely take on projects it used to turn down because it couldn't spare the engineers to build and maintain them.

The machines are rented. The factory is yours.
