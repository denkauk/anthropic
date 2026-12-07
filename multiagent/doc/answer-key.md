# Answer Key & Scoring Guide

This file contains the consolidated answer key, scoring guide, study tips, and exam traps for the full 100-question practice test.

# Answer Key Summary

## Section 1 (Hub-and-Spoke): 1-20
1.B 2.C 3.A 4.B 5.B 6.B 7.A,B,D 8.B 9.B 10.B  
11.B 12.C 13.A,B,D,E 14.C 15.B 16.B 17.C 18.B 19.A 20.A

## Section 2 (Context Isolation): 21-40
21.B 22.B 23.A 24.B 25.A,C,E 26.B 27.B 28.B 29.B 30.B  
31.A,B,D 32.C 33.A 34.B 35.A 36.B 37.B 38.A 39.A,B,D,E 40.B

## Section 3 (Task Decomposition): 41-60
41.B 42.B 43.C 44.C 45.A,C,E 46.B 47.B 48.B 49.B 50.B  
51.A,B,C,E 52.B 53.B 54.B 55.B 56.A 57.A,B,C,E 58.B 59.A 60.B

## Section 4 (Parallel & Forking): 61-80
61.B 62.C 63.B 64.C 65.A,B,D 66.B 67.B 68.B 69.B 70.B  
71.A,B,C 72.B 73.B 74.C 75.B 76.B 77.A 78.B 79.B,C,D 80.A

## Section 5 (Tool-Based): 81-90
81.B 82.B 83.B 84.B 85.A,B,C 86.B 87.B 88.B 89.B 90.A,B,C

## Section 6 (Advanced): 91-100
91.A 92.B 93.B 94.B 95.A,B,C,E 96.A 97.B 98.A 99.B 100.C

---

# Scoring Guide

- **90-100**: Expert level - Ready for complex multi-agent architectures
- **80-89**: Advanced - Strong understanding, minor gaps
- **70-79**: Passing - Competent, needs practice on advanced topics
- **Below 70**: Needs review - Revisit theory and code implementation

---

# Study Tips for Weak Areas

### If you struggled with Hub-and-Spoke (Q1-20):
- Review coordinator responsibilities vs. subagent responsibilities
- Practice identifying when tasks should be decomposed
- Study the code example's CoordinatorAgent class

### If you struggled with Context Isolation (Q21-40):
- Focus on the AgentContext dataclass pattern
- Calculate token savings from isolation exercises
- Review the token bloat quadratic growth concept

### If you struggled with Task Decomposition (Q41-60):
- Practice the "Goldilocks principle" on real user queries
- Study coverage gap examples
- Review the decompose_task() method implementation

### If you struggled with Parallel Execution (Q61-80):
- Understand dependency graphs and when parallel is safe
- Practice identifying independent vs. dependent tasks
- Review asyncio.gather() patterns

### If you struggled with Advanced Topics (Q81-100):
- Study production error handling patterns
- Review end-to-end orchestration flows
- Practice designing systems for both simple and complex queries

---

**Certification Tip:** The actual Claude Certified Architect exam emphasizes practical scenario-based questions. For each concept, ensure you can both explain it theoretically AND implement it in code.