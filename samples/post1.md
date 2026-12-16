## title Amazon Ergo Is Here. Here’s What Agencies Can Do With It Today.

## subheading What changed on December 1

On December 1, Amazon released Ergo-1.0, an open-weight foundation model built for agentic coding and long-running professional work. It runs on Amazon Bedrock, handles a context window of one million tokens, and costs $1 per million input tokens and $3 per million output tokens on Bedrock’s global endpoint. Because the weights are open, an organization can also download the model and run it on its own infrastructure.

That last point is the one public-sector leaders should notice. Amazon’s Peter DeSantis told CNBC that customers want U.S.-built open-weight models because of “uncertainty around security and regulation and supply chain access.” Public-sector buyers will recognize all three.

## Subheading Why this release deserves an agency’s attention

Most model launches don’t change anything for a state agency. This one might, for three reasons.

Federal policy is pointed in this direction. OMB Memoranda M-25-21 and M-25-22 direct agencies toward “maximizing the use of American AI” and away from vendor lock-in. An American-built model whose weights you can hold is a direct answer to both. The memos bind federal agencies, not states. But many state programs run on federal funding and work alongside federal partners, so federal direction is a useful signal of the questions state procurement will start asking.

Demand is already there. AI is the number one priority for state CIOs in NASCIO’s 2026 Top Ten. At the federal level, GAO found that generative AI use cases across 11 agencies grew from 32 to 282 between 2023 and 2024.

The cost changes the math on long documents. Program staff live in long documents: policy manuals, case files, grant applications, federal guidance. A million-token context at this price makes it practical to work with a whole manual instead of excerpts.

## Subheading What Ergo is not cleared for yet

Here is the part that matters most for procurement, and it should be read before any pilot is scoped.

Ergo is not available in AWS GovCloud (US). As of this writing it does not appear on AWS’s list of Bedrock models with FedRAMP or DoD IL4/IL5 authorization. Bedrock itself has held FedRAMP High in GovCloud since August 2024, but AWS authorizes models one at a time. A Bedrock authorization does not cover a model that isn’t on that list.

The U.S. endpoint is commercial cloud. Ergo’s U.S. inference profile processes requests in AWS’s commercial us-east-2 (Ohio) Region, and in-Region inference isn’t supported. That is fine for public information. It isn’t the right place for protected health information, federal tax information, or anything else covered by your data-use agreements.

Amazon draws its own line on high-risk use. Ergo’s acceptable use policy says the model is “not intended, designed, or validated” for uses classified as high-risk under the EU AI Act. U.S. agencies aren’t bound by that law, but eligibility and benefits decisions sit squarely in the category it describes. M-25-21 has its own “high-impact AI” category for the same kind of decision. Treat both as a signal that Ergo belongs in staff-assist work with a human checking the output, not in determinations.

How long might GovCloud take? AWS’s recent history varies widely. Claude Sonnet 5 reached GovCloud about three weeks after its commercial launch. Claude 3.7 Sonnet took about four and a half months. Nobody outside AWS can tell you which path Ergo will follow, so plan for both.

## Subheading What agencies can do with Ergo now

The gap between “released” and “authorized” doesn’t have to be idle time. Some work fits commercial Bedrock today because it involves no protected data, and agencies are already doing similar work with other models.

Rewrite policy in plain language. Ohio’s Department of Job and Family Services used generative AI on Amazon Bedrock to rewrite a 470-page unemployment policy manual in plain language, and reports that staff research time fell by about 30%. Public policy manuals contain no client data, and Ergo’s long context suits the task.

Build and test the agent logic, not the production agent. Ergo is designed for agentic coding. Your team can use it to prototype intake flows, test prompts against synthetic cases, and build the evaluation sets that any production model will later have to pass. When a model is authorized for your data, the hard work is already done.

Draft from public sources. Summarizing federal guidance, comparing state plan amendments, and drafting first versions of public notices all run on information that is already published. Pennsylvania’s state-employee pilot of a different tool found summarizing and drafting to be among its most common uses.

Evaluate it against the models you already have. Run Ergo side by side with the models available in your authorized environment, on the same synthetic tasks. Look at accuracy and at refusals, not only at speed or price. Amazon’s own published benchmarks show Ergo trailing some open and closed models on several coding tests, so test it on your actual work before you form a view.

Two people sort documents: public pages go into an open tray, sensitive records into a locked vault

## Subheading How to prepare

Sort your use cases by data, not by enthusiasm. List each candidate and the most sensitive data it would touch. Anything that touches client records waits for an authorized model.
Decide where the model will run. You have three options: commercial Bedrock, GovCloud once Ergo is authorized there, or self-hosting the open weights in your own authorized environment. Self-hosting gives you the most control and the most operational responsibility.
Check the connection to your systems of record. Salesforce Agentforce supports bringing your own model from Amazon Bedrock. Before you plan around it, confirm with Salesforce that Ergo is one of the supported choices and that the option is available in your org, including Government Cloud if that is where you run.
Build the evaluation set now. Synthetic cases, expected answers, and the failure modes you care about. That set outlives any single model.
Write the human-review step into the process. Decide which outputs a worker must confirm before anything reaches a constituent or a case file, as DC’s Child and Family Services Agency does with AI-drafted contact notes.
Watch AWS’s [FedRAMP model list](https://aws.amazon.com/compliance/services-in-scope/FedRAMP/amazon-bedrock-models/). That page, not the launch announcement, tells you when Ergo is ready for regulated workloads.

## Subheading Where Brite helps

We work with state health and human services agencies and federal programs on the systems where caseworkers actually spend their day. We can help you sort use cases by data sensitivity, build the evaluation sets that make a model choice defensible, and connect an authorized model to Salesforce when it’s ready for your data. New models will keep arriving. The groundwork is what makes each one usable.
