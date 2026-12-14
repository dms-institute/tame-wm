# Communication for goal achievement under receiver uncertainty

Working note. All sets are finite and nonempty. Logs are binary unless marked ln.

## Protocol

A sender observes a task instance x in X. A team has private local observations y_i and frozen world models W_i. Let U(x) contain every possible joint configuration u of observations and models conditional on x. The sender knows U, but does not observe u. A public fixed-length message selects one joint policy p from a pre-agreed menu P. Each agent executes p_i(W_i,y_i). The menu encodes the agents' actual capabilities. A goal predicate G(x,u,a) scores the joint action. To demand a change, include the default action in the predicate and specify which changes count.

Define S_p as the set of x for which every u in U(x) satisfies G(x,u,p(u)). Assume these sets cover X. Otherwise no amount of one-way communication suffices. Codebook installation is free. Zero bits allows one pre-agreed policy. For a fixed default require that policy at zero bits.

## One use

Let K be the minimum number of S_p covering X. The exact worst-case cost is ceil(log K). Every accessible message induces a policy so its successful inputs must cover X together with the other messages. Conversely the sender indexes a covering policy that works for x.

For any nonnegative weights w on X with positive sum, K is at least sum(w) divided by the maximum weight covered by one policy. This follows by summing over a cover. Concentrating weight on difficult instances can strengthen the uniform bound.

## Independent repetitions with coordinatewise execution

Allow the sender to encode an entire block jointly. Each decoded entry is a sequence of n policies, each executed on its own local observation. All n goals must hold. Thus success sets are Cartesian products. This restriction matters if receivers can exploit observations across tasks.

Write T for the minimum sum of nonnegative policy weights z_p such that each x receives at least unit total weight from policies covering it. Linear programming duality gives T as the maximum total input weight with at most unit weight per success set.

For block cover size K_n,

    T^n <= K_n <= floor(T^n n ln |X|) + 1.

Product dual weights give the lower bound since each rectangle has weight at most one. For the upper bound sample each coordinate independently with probability z_p/T. A given input block is covered with probability at least T^(-n). After M independently sampled entries the expected number missed is at most |X|^n exp(-M/T^n), strictly below one for the stated choice. Hence some codebook covers all blocks. Dividing ceil(log K_n) by n yields limiting rate log T.

Equivalently the rate is minus log of the best worst-case success probability of a randomized policy chosen without seeing x. Normalize an optimal fractional cover to obtain the lottery. Conversely divide any lottery by its minimum success probability to obtain a fractional cover, provided that probability is positive. The lottery is a proof device. The final protocol guarantees success.

This uses standard fractional covering ideas (see [Lovász, 1975](https://www.sciencedirect.com/science/article/pii/0012365X75900588)). No novelty claim.

## Exact price of uncertainty in a query

Let x be k independent unrestricted bits. The receiver privately knows an index j and must output x_j. If the sender knows j, one bit suffices and is necessary. If j is hidden, every policy is a table of answers and succeeds on at most one x. Exactly k bits are necessary and sufficient. If a preliminary signal tells the sender which of r equal groups contains j, for r dividing k, the forward cost is k/r bits by the same argument restricted to that group. Total cost including a fixed-length group index is ceil(log r) + k/r. No optimality claim over unrestricted interaction.

## Model mismatch should be measured through policy success

For two menus on the same tasks, if every old success set can be covered by at most d new sets, replacing each old policy by its cover gives K_new <= d K_old and T_new <= d T_old. For fractional weights give every replacement the old weight and add contributions. Thus the rate penalty is at most log d. The same proof allows fractional replacement covers of cost d. This is a directed comparison. It ignores all model differences irrelevant to the goal.

## Small check

One of three routes is blocked. Choose any other. Each policy covers two inputs. Uniform dual weights and policy weights of 1/2 give T = 3/2. The accompanying [enumeration](../tests/iterated_dynamics/check.py) exhaustively verifies K_1=2, K_2=3, K_3=5. The example concerns action selection without private observations. No geometric wire cost or arithmetic tensor theorem is assumed.
