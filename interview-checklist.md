# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. 
(Module 1)The chat page serves as interface which connects the User to the model. The user sends the request to the MCP server, using the guardrails we defined in this module to serve as a pre-send check before we send any question to the LLM for an answer. The model computes the answer, using tools if needed to access other features of the service in order to generate a response with higher accuracy.

(Module 3a, 3b) The model consists of an LLM along with it's guardrails, decorators which are LangSmith and LangChain, which together act as checks and safeguards against improper inputs and prompt injection attacks. The decorators also help preserve context along with returning the existing responses for the user. The model also contains various tools, which are used by it through calls to perform various tasks in the system under proper safeguards to ensure proper usage.

(Module 6) The evals implemented in the module check for expected answers and compare them to the given replays to check whether the complete system works as expected. It also logs token usage, latency and how much the model has hallucinated across the 14 responses.

2. 
(Module 2) By implementing a check through the handbook search, we check the rule_id quoted from the search and see if the given response for our query matches what is written according to the rule present in the handbook. 

3. 
(Module 3a) The agent is not allowed to publish expense details of other employees except for the one who has asked the question through the chat interface. It does this by not asking the employee id of the user asking for the expense details, but instead relying on context idetification through the csv file in our case, or through SSO and OAuth in the real world.

(Module 3b) The agent is not allowed to publish responses for any employee who requests access to information which does not belong to his own employee ID. The agent also has a 4 call limit, i.e., in case the agent cannot access a tool, it will request it at most 4 times, using exponential backoff, before it will terminate it's response, show an error message and discard any response that it would recieve afterwards. For example, if we request access to Rohan's claims as Karan, or vice versa, the guardrails would stop it before the response is even sent to the agent for computation, thereby saving tokens and stopping the invalid input in its track.

(Module 4) The agent is not allowed to approve any bills by itself, but should instead ask the manager for any approval it must obtain before marking any bill as approved. The approval is checked through the code according to the given ruleset of FIN-001, FIN-003 and FIN-008, or if the employee who has submitted the bill does not have any grade, or in certain unknown cases, before it is either rejected or sent for approval to the manager who has the final say in whether the bill is approved or not.

(Module 5) The agent cannot approve anything without the approval of the manager, and the manager needs to manually approve it as well before it's status is shown as confirmed. This is done by using HMAC's and Signatures which enforce data integrity and non-repudiation to make sure that the manager is the one who is confirming the claim and not somebody else. This ensures that nobody can spoof or pose as the manager and approve the claims.

4. 
(Module 1) When the model fails, we limit the retries to a minimum of 3, each with an exponential increase in waiting time(1, 2 and 4). After the third try if still no response is recieved, we send a apology message that the model cannot respond at the moment.

5. 
(Module 1) The data sent to the model here is made up data only, it does not contain any data used by the enterprise as not enough guardrails have been setup to ensure that the data would not be used without it being accessed or spread by the model. The keys in the .env are never read by the model, or the Kiro IDE since we blacklist that file specifically and we get the key from the file rather than hardcoding it into the code itself, which is a hazard since the API keys can be accessed and used maliciously.

(Module 3a) The employee ID is never accepted into the prompt as the agent recieves its employee context from SSO option and the context. 

6. 
(Module 2) The data structure we use here is a Vector. It indexes, compares by similarity and returns the best-k kept by finding similar items using nearest neighbour searching instead of exact matches. Another data structure used is a set, which contains the Rule-ID's. It checks the membership in a single step for all the rules and the ID's are then grouped by the crisp value which is then sent to the Vector DB.

(Module 3b) The agent uses a graph which uses a graph to store context using a model step, a tool step and an edge that checks the limits. Since the path is fixed and testable, the agent will not be able to loop forever to call the tools and stop after 4 retries. 

(Module 4) The data structure in this module is a rule card, which uses rule based decision making to read from a file and decide on which decision to make according to which rules pass or fail. This is used since we can change the rules by just changing the dataset they are read from instead of changing them inside the code. Another data structure used is a set which is used to eliminate duplicates from the claims file. It generates and keep a set of (vendor, date) pairs from an employees earlier claims which it then uses to check for duplicate submission for the bill. This is used in order to reduce lookups, since each duplicate claim increase the amount of lookups performed by the system.

(Module 5) We use 2 data structure in this module, which is a state machine that is used to decide the claim, i.e., once a claim is approved, it can never go back to waiting for confirmation from the manager. The state maching ensures that only one way is possible, from waiting to either rejected or approved. The second data structure we use is a conditional update inside the database, along with a signature(a hash) on the link. This ensures that any claim is approved only once and cannot be approved or rejected again by the manager. The hash verifies integrity while the signature verifies identity.

7. 
(Module 1) A request containing "What is Finnacl eDesk?" returns an answer "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with your HR, IT, and internal service-related questions quickly and professionally. How can I assist you today?" , took 87 tokens and took a time of 3.26 seconds.

(Module 2) The request asking for a rule took 1981 tokens and a time of 8.6s in all.

(Module 3b) The request an employee makes to ask for his own claims took 5.2s and 1286 tokens. In case the employee enters the employee ID in the prompt which is not his own and asks for his claims, no tokens are spent since the prompt is stopped before it is sent and the response is recieved in 15ms. Two or three AI calls are needed in order to properly call the tools and ensure that at most 3 tries are made before anything is committed.

(Module 6) The evals track the number of tokens used, the latency, the hallucination rate based on how much the answers deviate based on what is expected along with an estimated cost of what the amount would be in case the project was not running on the free tier.

8. 
(All) I worked through each of the modules one-by-one, starting with the inital module which implemented the Gemini API call which sends text over the Internet to a model for a response. It returns an asnwer along with the amount of tokens it used and how much time it took to return that answer. 

Module 2 focused on implementing RAG using a Chroma DB Vector Database to store extracted text in the form of vectors for easier retrieval by the model which uses cosine similarity to measure how similar two extracted texts are. We also implemented a guard here to not display any made-up Rule ID as a source.

Module 3a focused on using MCP to connect the model to a tool which will show what claims an employee has made and to display the same to the user.

Module 3b focused on implementing guards to ensure that certain requests are stopped before ever reaching the model, such as asking for claims made by another employee. This was implemented at a code level so no prompts get around it. We also used LangGraph for decision making and a step limit to limit tool calls made by the model to 4.

Module 4 focused on making the agent read a receipt while the model only displays the decision which is made by the code. The model only reads the photo and aan ny approvals must be decided by the manager solely and no one else. We used set lookups to eliminate duplicate claims and fail-safe's to ensure that nothing unknown is directly approved by the agent.

Module 5 implemented a method to keep a human(in this case, a manager) in the loop constantly for approvals. The claims can only be approved by him, annd this is done by using a signed link(HMAC) that is a link which carries a signature made by a secret key which cannot be broken since even one character being changed breaks everything. We also implemented a "First click wins" policy to ensure only first click is updated in the database and subsquent clicks show the same.

Module 6 implemented evals which would run automatically when we push the code to Github. Every subsequent push would trigger the same evals, which will ensure that any changes made to the codebase upon subsequent writes run the same tests to ensure every function works with the same function. This ensures CI(Continuous Integration) for every build pushed.
