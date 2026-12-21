% =====================================
% KinLogic - Family Relationship System
% =====================================

% Gender
male(ali).
male(usman).
male(ahmed).
male(bilal).
male(ahsan).

female(fatima).
female(maria).
female(aisha).
female(sara).
female(nadia).

% Parent Facts
parent(ali, usman).
parent(fatima, usman).

parent(usman, ahmed).
parent(maria, ahmed).

parent(usman, bilal).
parent(maria, bilal).

parent(usman, nadia).
parent(maria, nadia).

parent(ahmed, ahsan).
parent(aisha, ahsan).

parent(ahmed, sara).
parent(aisha, sara).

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