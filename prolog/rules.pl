% =====================================
% KinLogic - Prolog Reasoning Rules
% =====================================

% Dynamic Facts (loaded from SQLite)
:- dynamic parent/2.
:- dynamic male/1.
:- dynamic female/1.
:- dynamic spouse_fact/2.

% Father
father(X,Y) :-
    male(X),
    parent(X,Y).

% Mother
mother(X,Y) :-
    female(X),
    parent(X,Y).

% Child
child(X,Y) :-
    parent(Y,X).

% Spouse
spouse(X,Y) :-
    spouse_fact(X,Y).

% Husband
husband(X,Y) :-
    male(X),
    spouse_fact(X,Y).

% Wife
wife(X,Y) :-
    female(X),
    spouse_fact(X,Y).

% Sibling
sibling(X,Y) :-
    father(F,X),
    father(F,Y),
    mother(M,X),
    mother(M,Y),
    X \= Y.

% Brother
brother(X,Y) :-
    male(X),
    sibling(X,Y).

% Sister
sister(X,Y) :-
    female(X),
    sibling(X,Y).

% Grandparent
grandparent(X,Y) :-
    parent(X,Z),
    parent(Z,Y).

% Grandfather
grandfather(X,Y) :-
    male(X),
    grandparent(X,Y).

% Grandmother
grandmother(X,Y) :-
    female(X),
    grandparent(X,Y).

% Uncle
uncle(X,Y) :-
    male(X),
    sibling(X,Z),
    parent(Z,Y).

% Aunt
aunt(X,Y) :-
    female(X),
    sibling(X,Z),
    parent(Z,Y).

% Cousin
cousin(X,Y) :-
    parent(A,X),
    parent(B,Y),
    sibling(A,B),
    X \= Y.

% Great Grandparent
great_grandparent(X,Y) :-
    parent(X,A),
    parent(A,B),
    parent(B,Y).