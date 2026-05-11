% =========================================
% Dynamic Facts
% =========================================

:- dynamic suspect/1.
:- dynamic victim/1.
:- dynamic crime_scene/1.

:- dynamic location/2.
:- dynamic motive/2.

:- dynamic has_access/2.
:- dynamic cause_of_death/2.

:- dynamic fled/1.
:- dynamic lied/1.

:- dynamic verified_alibi/1.

:- dynamic gold_truth/1.

% =========================================
% Main Menu
% =========================================

start :-
    nl,
    writeln('--- MURDER MYSTERY SYSTEM ---'),
    writeln('1. Load Puzzle'),
    writeln('2. View Facts'),
    writeln('3. Solve Mystery'),
    writeln('4. Explain Suspects'),
    writeln('5. Exit'),
    read(Choice),
    handle(Choice).

handle(1) :- load_puzzle, start.
handle(2) :- show_facts, start.
handle(3) :- solve_case, start.
handle(4) :- explain_all, start.
handle(5) :- writeln('Goodbye.').

% =========================================
% Load Puzzle
% =========================================

load_puzzle :-
    nl,
    writeln('Choose a story to load:'),
    writeln('1. story1'),
    writeln('2. story2'),
    writeln('3. story3'),
    writeln('4. story4'),
    read(Choice),
    story_file(Choice, File),
    !,
    ( exists_file(File) ->
        retract_all_data,
        consult(File),
        format('Puzzle loaded from ~w.~n', [File])
    ;
        format('Missing ~w~n', [File])
    ).

load_puzzle :-
    writeln('Invalid selection. Please choose 1, 2, 3, or 4.').

story_file(1, 'story1.pl').
story_file(2, 'story2.pl').
story_file(3, 'story3.pl').
story_file(4, 'story4.pl').

% =========================================
% Show Facts
% =========================================

show_facts :-
    nl,
    writeln('--- FACT BASE ---'),
    listing(suspect/1),
    listing(location/2),
    listing(motive/2),
    listing(has_access/2),
    listing(fled/1),
    listing(lied/1).

% =========================================
% Solve Case
% =========================================

solve_case :-

    find_best_suspect(Suspect, Score),

    nl,
    writeln('--- SOLUTION ---'),

    ( Score >= 5 ->
        format('Most likely killer: ~w~n', [Suspect]),
        format('Confidence score: ~w~n', [Score]),
        verify_with_gold(Suspect)
    ;
        writeln('Insufficient evidence to determine killer.')
    ).

% =========================================
% Best Suspect Selection
% =========================================

find_best_suspect(Best, BestScore) :-

    findall(
        Score-S,
        suspect_score(S, Score),
        Pairs
    ),

    Pairs \= [],

    max_member(BestScore-Best, Pairs).

% =========================================
% Total Evidence Score
% =========================================

suspect_score(Suspect, Total) :-

    suspect(Suspect),

    motive_points(Suspect, M),
    opportunity_points(Suspect, O),
    means_points(Suspect, Me),
    behavior_points(Suspect, B),
    alibi_penalty(Suspect, A),

    Total is M + O + Me + B - A.

% =========================================
% Motive Scoring
% =========================================

motive_points(S, Total) :-

    findall(
        Score,
        motive_value(S, Score),
        Scores
    ),

    sum_list(Scores, Total).

motive_value(S, 3) :-
    motive(S, inheritance).

motive_value(S, 2) :-
    motive(S, revenge).

motive_value(S, 2) :-
    motive(S, financial_gain).

motive_value(S, 1) :-
    motive(S, silencing).

% =========================================
% Opportunity
% =========================================

opportunity_points(S, 4) :-
    crime_scene(Scene),
    location(S, Scene), !.

opportunity_points(_, 0).

% =========================================
% Means
% =========================================

means_points(S, 5) :-
    victim(V),
    cause_of_death(V, Weapon),
    has_access(S, Weapon), !.

means_points(_, 0).

% =========================================
% Suspicious Behavior
% =========================================

behavior_points(S, 3) :-
    fled(S), !.

behavior_points(S, 2) :-
    lied(S), !.

behavior_points(_, 0).

% =========================================
% Negative Evidence
% =========================================

alibi_penalty(S, 5) :-
    verified_alibi(S), !.

alibi_penalty(_, 0).

% =========================================
% Explanations
% =========================================

explain_all :-
    forall(
        suspect(S),
        explain_suspect(S)
    ).

explain_suspect(S) :-

    suspect_score(S, Total),

    nl,
    format('Suspect: ~w~n', [S]),
    format('Total Score: ~w~n', [Total]),

    explain_motive(S),
    explain_opportunity(S),
    explain_means(S),
    explain_behavior(S).

% =========================================
% Explanation Helpers
% =========================================

explain_motive(S) :-
    motive(S, M),
    format('  Motive: ~w~n', [M]),
    fail.
explain_motive(_).

explain_opportunity(S) :-
    crime_scene(Scene),
    location(S, Scene),
    format('  Present at crime scene: ~w~n', [Scene]),
    fail.
explain_opportunity(_).

explain_means(S) :-
    victim(V),
    cause_of_death(V, W),
    has_access(S, W),
    format('  Had access to: ~w~n', [W]),
    fail.
explain_means(_).

explain_behavior(S) :-
    fled(S),
    writeln('  Fled questioning'),
    fail.
explain_behavior(S) :-
    lied(S),
    writeln('  Lied to investigators'),
    fail.
explain_behavior(_).

% =========================================
% Gold Verification
% =========================================

verify_with_gold(S) :-
    gold_truth(G),

    ( S == G ->
        writeln('Ground truth matched.')
    ;
        format('Mismatch. Actual killer: ~w~n', [G])
    ).

% =========================================
% Cleanup
% =========================================

retract_all_data :-

    retractall(suspect(_)),
    retractall(victim(_)),
    retractall(crime_scene(_)),

    retractall(location(_,_)),
    retractall(motive(_,_)),

    retractall(has_access(_,_)),
    retractall(cause_of_death(_,_)),

    retractall(fled(_)),
    retractall(lied(_)),

    retractall(verified_alibi(_)),

    retractall(gold_truth(_)).