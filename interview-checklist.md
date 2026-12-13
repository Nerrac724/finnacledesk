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

1. (Module 3b) The chat page serves as interface which connects the User to the model. The user sends the request to the MCP server, using the guardrails we defined in this module to serve as a pre-send check before we send any question to the LLM for an answer. The model computes the answer, using tools if needed to access other features of the service in order to generate a response with higher accuracy. The model consists of an LLM along with it's guardrails, decorators which are LangSmith and LangChain, which together act as checks and safeguards against improper inputs and prompt injection attacks. The decorators also help preserve context along with returning the existing responses for the user.
2. (Module 2) By implementing a check through the handbook search, we check the rule_id quoted from the search and see if the given response for our query matches what is written according to the rule present in the handbook. 
3. (Module 3a) The agent is not allowed to publish expense details of other employees except for the one who has asked the question through the chat interface. It does this by not asking the employee id of the user asking for the expense details, but instead relying on context idetification through the csv file in our case, or through SSO and OAuth in the real world.
(Module 3b) The agent is not allowed to publish responses for any employee who requests access to information which does not belong to his own employee ID. The agent also has a 4 call limit, i.e., in case the agent cannot access a tool, it will request it at most 4 times, using exponential backoff, before it will terminate it's response, show an error message and discard any response that it would recieve afterwards. For example, if we request access to Rohan's claims as Karan, or vice versa, the guardrails would stop it before the response is even sent to the agent for computation, thereby saving tokens and stopping the invalid input in its track.
4. When the model fails, we limit the retries to a minimum of 3, each with an exponential increase in waiting time(1, 2 and 4). After the third try if still no response is recieved, we send a apology message that the model cannot respond at the moment.
5.
6. (Module 2) The data structure we use here is a Vector. It indexes, compares by similarity and returns the best-k kept by finding similar items using nearest neighbour searching instead of exact matches. Another data structure used is a set, which contains the Rule-ID's. It checks the membership in a single step for all the rules and the ID's are then grouped by the crisp value which is then sent to the Vector DB.
7. (Module 1) A request containing "What is Finnacl eDesk?" returns an answer "I am FinnacleDesk, the FinWorks employee service desk assistant. I am here to help you with your HR, IT, and internal service-related questions quickly and professionally. How can I assist you today?" , took 87 tokens and took a time of 3.26 seconds.
8.
