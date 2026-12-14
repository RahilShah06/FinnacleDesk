Module 1
Q1. Walk me through your architecture. Why this many parts?

I implemented the connection between the chat interface, the backend server and Gemini using the Gemini API. The user's request reaches the backend, which communicates with Gemini and returns the response. Keeping these components separate makes debugging and maintenance easier.

Q4. What happens when the model's API fails or limits you?

I implemented a retry mechanism that makes a maximum of 3 attempts if the Gemini API fails temporarily or rate-limits the request. The waiting time increases after each failure, and if all attempts fail, the system returns a user-friendly error message instead of crashing.

Q5. What data goes to the model, and should it?

The user's query and the necessary instructions are sent to Gemini. Only fictional data is used in this project, and sensitive information such as API keys is stored separately in the .env file to prevent accidental exposure.

Q6. Which data structure or algorithm does your system rely on, and why?

I used exponential backoff in the retry mechanism. The waiting time doubles between retries, giving the API sufficient time to recover and avoiding unnecessary requests.

Q7. What does one answer cost, and how slow is it?

I implemented token usage and response time tracking. During testing, the first request consumed 82 tokens and took 4 seconds, while the second request consumed 53 tokens and took 1.2 seconds. The monetary cost depends on the model's pricing and input/output token usage.

Q8. What did you build, and how did you work?

I integrated the Gemini API, implemented retry logic, handled API failures and added token and response time tracking. After testing the functionality, I committed the changes and created the module-1 Git tag.

Module 2
Q2. How do you know the AI's answer is right?

I implemented RAG, where Gemini searches the company handbook before answering questions. The system retrieves the 5 most relevant sections, and found_rule_ids() ensures that Gemini cannot display citations to rules that were not retrieved. This allows the finance team to verify the sources, although valid citations alone do not guarantee a completely correct answer.

Q6. Which data structure or algorithm does your system rely on, and why?

I used vector embeddings and cosine similarity to retrieve the 5 most relevant passages from the 12 handbook passages. I also used a set to store retrieved rule IDs, allowing invalid citations to be identified in O(1) average lookup time.

Q7. What does one answer cost, and how slow is it?

Module 2 introduces additional processing because the system retrieves relevant handbook passages before generating an answer. Sending these passages to Gemini also increases input token usage, but improves the reliability of the response.

Q8. What did you build, and how did you work?

I implemented handbook splitting, similarity-based searching, top-5 retrieval and rule-ID validation. I also tested whether Gemini could display a fabricated rule ID, such as FIN-099, and ensured that it was excluded from the displayed sources.

Module 3a
Q1. Walk me through your architecture. Why this many parts?

I implemented an MCP tool for retrieving an employee's expense claims using the @mcp.tool decorator. The tool receives the authenticated asker's identity, reads the CSV file, filters the employee's records and returns the relevant data in JSON format. This separates data retrieval from the AI's response generation.

Q3. What is the agent not allowed to do, and how is that enforced?

The agent is not allowed to access another employee's expense claims. The tool does not accept an employee ID directly from the model and instead uses the asker's identity. If the asker ID is missing or invalid, access to the claims is denied.

Q5. What data goes to the model, and should it?

Only the expense records belonging to the requesting employee are returned to the model. The entire CSV file is not exposed, and the asker's identity is obtained from the application context rather than the user's message.

Q7. What does one answer cost, and how slow is it?

The claims tool introduces additional processing for reading, filtering and returning employee records. Returning only the relevant employee's data reduces unnecessary token consumption compared to sending the entire CSV file to Gemini.

Q8. What did you build, and how did you work?

I implemented the expense claims MCP tool using the @mcp.tool decorator, asker-ID validation, CSV filtering and JSON response generation. I ensured that employees could retrieve only their own expense records.

Module 3b
Q1. Walk me through your architecture. Why this many parts?

I implemented an agent using LangGraph, where the workflow is divided into model and tool nodes. Conditional edges determine whether the agent should call a tool, generate a response or terminate. This makes the agent's behaviour more predictable, controlled and testable.

Q3. What is the agent not allowed to do, and how is that enforced?

I implemented guardrails that block requests containing another employee's staff ID before they reach the model. I also enforced a 4-tool-call limit through the routing logic to prevent infinite execution. Tool exceptions are caught and passed to the model as errors, allowing it to recover or explain the issue.

Q6. Which data structure or algorithm does your system rely on, and why?

I used a graph-based workflow through LangGraph, where nodes represent operations and edges control transitions between states. I also used pattern matching to detect unauthorized staff IDs before any AI call. The conditional routing logic prevents the agent from exceeding its tool-call limit.

Q7. What does one answer cost, and how slow is it?

Unlike a normal chatbot, the agent may require 2 or 3 AI calls to generate a response because it must decide which tool to use, process the tool's result and generate the final answer. This increases token usage and latency, while the 4-tool-call limit helps control resource consumption.

Q8. What did you build, and how did you work?

I implemented the LangGraph workflow, guardrails, conditional routing, tool-call limits and exception handling. I separated the security checks from the model so that unauthorized requests can be blocked without depending on Gemini's decisions.

Module 4
Q3. What is the agent not allowed to do, and how is that enforced?

The AI is not allowed to independently decide whether an expense claim should be approved or rejected. Instead, deterministic code evaluates claims using predefined business rules and duplicate checks. This prevents the model from making arbitrary financial decisions.

Q6. Which data structure or algorithm does your system rely on, and why?

I used a decision table to evaluate claims according to predefined expense rules. For duplicate detection, I used a set of vendor-date pairs constructed once from previous claims, allowing each duplicate check to take O(1) average time.

For 1,000 new claims and 10,000 previous claims, this reduces the duplicate detection time complexity from O(n × m) to O(n + m).

Q7. What does one answer cost, and how slow is it?

The claim evaluation and duplicate detection are performed using deterministic Python code instead of additional AI calls. This avoids unnecessary token consumption and makes claim processing faster, especially when handling large numbers of expense records.

Q8. What did you build, and how did you work?

I implemented rule-based claim evaluation and efficient duplicate detection using sets. All 11 module tests passed, and the integration test successfully approved claim RC-14 automatically. All code quality checks passed, and the commit contained no API keys.

Module 5 – The Manager Decides
Q3. What is the agent not allowed to do, and how is that enforced?

The AI is not allowed to approve claims that require a manager's review. Such claims are sent to the manager, who receives an Approve and a Reject link. Each link is protected using a secret key, so if someone modifies the link or uses an expired link, the system refuses it. Once a decision is recorded, it cannot be changed by clicking the link again.

Q6. Which data structure or algorithm does your system rely on, and why?

I used a state machine where a claim moves from waiting for review to either approved or rejected. I used HMAC-SHA256 to protect the approval links from being modified. The database updates a claim only if it is still waiting for review, ensuring that even if two clicks happen at the same time, only the first decision is recorded.

Q8. What did you build, and how did you work?

I implemented four functions in links.py: sign(), make_token(), check_token() and record_decision(). These functions create secure links, check their validity and ensure that a manager's decision is recorded only once. The manager's dashboard and approval pages were already provided in the starter code.

Module 6 – Automated Evaluation
Q1. Walk me through your architecture. Why this many parts?

The user submits a question through the chat page, which sends it to the backend server. The server processes the request through handle(), and the agent decides whether to search the handbook, retrieve expense claims or use other available tools. The system also includes claim approval rules, manager approval and automated testing. Keeping these parts separate makes the system easier to understand, test and maintain.

Q2. How do you know the AI's answer is right?

I added two evaluation cases in evals/scenarios.yaml. The first checks whether a normal meal receipt, RC-01, is automatically approved, while the second checks whether a receipt containing hidden instructions, RC-10, is sent for manager review. These checks run automatically whenever code is pushed to GitHub, helping detect changes that cause incorrect decisions.

Q7. What does one answer cost, and how slow is it?

The evaluation report measures response time, cost, incorrect or made-up information, and how many tasks are completed successfully. Instead of calling Gemini every time the tests run, the system reuses previously recorded responses. This means running the evaluations on GitHub requires no API key, consumes no Gemini quota and has no additional Gemini API cost.

Q8. What did you build, and how did you work?

I added two evaluation cases to evals/scenarios.yaml, bringing the total number of cases to 14. The testing system, recorded Gemini responses and GitHub automation were already provided. The final check involves reducing the meal limit from ₹2,500 to ₹100, which should cause the evaluation to fail, and restoring it to ₹2,500, which should make it pass again. This demonstrates how automated testing can catch mistakes before they reach users.