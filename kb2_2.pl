% --- board helpers --------------------------------------------------------

% convert index to row/col
index_rowcol(Index, Row, Col) :-
    Row is Index // 8,
    Col is Index mod 8
.

% convert row/col to index
rowcol_index(Row, Col, Index) :-
    Index is Row*8 + Col
.

% check if row/col is in bounds
in_bounds(Row, Col) :-
    Row >= 0, 
    Row =< 7,
    Col >= 0, 
    Col =< 7
.

% replace nth0 element in list
% replace_nth0(Index, List, Element, NewList)
replace_nth0(0, [_|T], Element, NewList):-
    NewList = [Element|T]
.
replace_nth0(Index, [H|T], Element, NewList) :-
    Index > 0,
    I1 is Index - 1,
    replace_nth0(I1, T, Element, NewSublist),
    NewList = [H|NewSublist]
.

% maybe_promote(+Player, +Piece, +LandingRow, -NewPiece)
% If a man reaches promotion row, it becomes a king
maybe_promote('Player', 'b', 0, 'B').     % Player man reaches top row
maybe_promote('AI', 'y', 7, 'Y').         % AI man reaches bottom row
maybe_promote(_, Piece, _, Piece).        % otherwise stays the same


% --- piece predicates ----------------------------------------------------

player_piece('Player', 'b').
player_piece('Player', 'B').

player_piece('AI', 'y').
player_piece('AI', 'Y').

is_man('b'). 
is_man('y').
is_king('B').
is_king('Y').

opponent('Player','AI').
opponent('AI','Player').
    
diagonal_dirs([(-1,-1), (-1,1), (1,-1), (1,1)]).

forward_dirs('Player', [(-1,-1), (-1,1)]).
forward_dirs('AI', [(1,-1), (1,1)]).

% --- non-capturing moves ------------------------------------------------

% men non-capture: 1 step forward into empty square
men_non_capture_moves(Player, Board, FromIndex, move(FromIndex, ToIndex, [])) :-
    nth0(FromIndex, Board, Piece),
    player_piece(Player, Piece),
    is_man(Piece),
    forward_dirs(Player, Fdirs),
    member((DR,DC), Fdirs),
    index_rowcol(FromIndex, R, C),
    R2 is R + DR, 
    C2 is C + DC,
    in_bounds(R2, C2),
    rowcol_index(R2, C2, ToIndex),
    nth0(ToIndex, Board, e)
.

% king non-capture: slide any number of empty squares along diagonals
king_non_capture_moves(Player, Board, FromIndex, move(FromIndex, ToIndex, [])) :-
    nth0(FromIndex, Board, Piece),
    player_piece(Player, Piece),
    is_king(Piece),
    diagonal_dirs(Dirs),
    member((DR,DC), Dirs),
    index_rowcol(FromIndex, R, C),
    slide_empty(Board, R, C, DR, DC, ToIndex)
.

% finds a ToIndex along (DR,DC) which is empty; enumerates all empty landing squares along the ray
slide_empty(Board, R, C, DR, DC, ToIndex) :-
    R1 is R + DR, 
    C1 is C + DC,
    in_bounds(R1, C1),
    rowcol_index(R1, C1, I1),
    nth0(I1, Board, 'e'),
    collect_slide(Board, I1, DR, DC, ToIndex)
.

collect_slide(Board, CurrIndex, DR, DC, ToIndex) :-
    ToIndex = CurrIndex;
    (
        index_rowcol(CurrIndex, R, C),
        R2 is R + DR,
        C2 is C + DC,
        in_bounds(R2, C2),
        rowcol_index(R2, C2, I2),
        nth0(I2, Board, 'e'),
        collect_slide(Board, I2, DR, DC, ToIndex)
    )
.

all_non_capture_moves(Player, Board, Moves) :-
    findall(
        Move,
        ( 
            nth0(Index, Board, Piece),
            Piece \= 'e',
            player_piece(Player, Piece),
            (
                is_man(Piece), 
                men_non_capture_moves(Player, Board, Index, Move); 
                is_king(Piece), 
                king_non_capture_moves(Player, Board, Index, Move)
            )
        ),
        MovesUnsorted
    ),
    sort(MovesUnsorted, Moves)
.

% --- capturing moves ------------------------------------------------

% for each piece of Player, find all possible capture chains from it
all_capture_moves(Player, Board, CaptureMoves) :-
    findall(move(FromIndex, ToIndex, Captured),
        (
            nth0(FromIndex, Board, Piece),
            \+ Piece == e,
            player_piece(Player, Piece),
            capture_chains_from(Player, Board, FromIndex, Piece, [], ToIndex, Captured)
        ),
        CaptureMovesUnfiltered),
    sort(CaptureMovesUnfiltered, CaptureMoves) % remove duplicates
. 

% This predicate recursively finds all capture sequences starting from FromIndex.
% CapturedSoFar prevents recapture of same piece.
% It produces all capture chains
capture_chains_from(Player, Board, FromIndex, Piece, CapturedSoFar, FinalLanding, CapturedList) :-
    % Check first if extensions are possible from here
    (   
        is_king(Piece)
            -> king_capture_extensions(Player, Board, FromIndex, Piece, CapturedSoFar, Extensions)
            ; man_capture_extensions(Player, Board, FromIndex, Piece, CapturedSoFar, Extensions)
    ),
    Extensions \= [],
    member(extension(LandingIndex, NewBoard, NewCapturedSoFar), Extensions),
    index_rowcol(LandingIndex, LandingRow, _),
    maybe_promote(Player, Piece, LandingRow, PromotedPiece),
    (
        % continue capture chain with promoted piece if applicable
        capture_chains_from(Player, NewBoard, LandingIndex, PromotedPiece, NewCapturedSoFar, FinalLanding, CapturedList)
    ;   % no further captures possible
        \+ (
            (is_king(PromotedPiece) -> king_capture_extensions(Player, NewBoard, LandingIndex, PromotedPiece, NewCapturedSoFar, NextExt), NextExt \= []
             ; man_capture_extensions(Player, NewBoard, LandingIndex, PromotedPiece, NewCapturedSoFar, NextExt), NextExt \= []
            )
        ),
        FinalLanding = LandingIndex,
        CapturedList = NewCapturedSoFar
    )
.


% man capture: adjacent enemy & landing beyond empty, any diagonal direction ---
man_capture_extensions(Player, Board, FromIndex, Piece, CapturedSoFar, Extensions) :-
    forward_dirs(Player, Dirs),
    findall(
        extension(LandingIndex, NewBoard, NewCaptured),
        (
            member((DR,DC), Dirs),
            index_rowcol(FromIndex, R, C),
            R1 is R + DR, 
            C1 is C + DC,
            in_bounds(R1, C1),
            rowcol_index(R1, C1, MidIndex),
            nth0(MidIndex, Board, MidPiece),
            MidPiece \= 'e',
            \+ player_piece(Player, MidPiece),  % enemy
            \+ member(MidIndex, CapturedSoFar),  % not already captured in this chain
            R2 is R + 2*DR, 
            C2 is C + 2*DC,
            in_bounds(R2, C2),
            rowcol_index(R2, C2, LandingIndex),
            nth0(LandingIndex, Board, 'e'),
            % perform capture: remove the enemy, move the piece
            replace_nth0(FromIndex, Board, 'e', B1),
            replace_nth0(MidIndex, B1, 'e', B2),
            replace_nth0(LandingIndex, B2, Piece, NewBoard),
            append(CapturedSoFar, [MidIndex], NewCaptured)
        ),
        Extensions
    )
.

% king capture: find enemy piece at any distance along diagonal, ensure squares up to enemy are empty,
% and there exists at least one empty landing square after enemy along same diagonal. For each possible landing square produce an extension.
king_capture_extensions(Player, Board, FromIndex, Piece, CapturedSoFar, Extensions) :-
    diagonal_dirs(Dirs),
    findall(extension(LandingIndex, NewBoard, NewCaptured),
        (
            member((DR,DC), Dirs),
            index_rowcol(FromIndex, R, C),
            scan_for_enemy(Board, R, C, DR, DC, 1, MidIndex),   % find an enemy at some distance
            MidIndex \= -1,
            nth0(MidIndex, Board, MidPiece),
            \+ player_piece(Player, MidPiece),
            \+ member(MidIndex, CapturedSoFar),
            % ensure squares between FromIndex (exclusive) and MidIndex (exclusive) are empty (scan_for_enemy enforces this)
            index_rowcol(MidIndex, MR, MC),
            % now there must be at least one empty square beyond MidIndex along same diag:
            Rb is MR + DR, 
            Cb is MC + DC,
            collect_landing_squares(Board, Rb, Cb, DR, DC, LandingIndex),
            % create new board where enemy at MidIndex removed and piece moved to LandingIndex
            replace_nth0(FromIndex, Board, 'e', B1),
            replace_nth0(MidIndex, B1, 'e', B2),
            replace_nth0(LandingIndex, B2, Piece, NewBoard),
            append(CapturedSoFar, [MidIndex], NewCaptured)
        ),
        ExtensionsUnflat
    ),
    Extensions = ExtensionsUnflat
.

% finds the first piece along ray (DR,DC) starting from (R+DR, C+DC), requiring all squares up to (exclusive) the enemy to be empty.
% returns MidIndex or -1 if none found.
scan_for_enemy(Board, R, C, DR, DC, Step, MidIndex) :-
    R1 is R + DR, 
    C1 is C + DC,
    in_bounds(R1, C1),
    rowcol_index(R1, C1, I1),
    nth0(I1, Board, P1),
    ( 
        P1 == 'e'
            -> NextStep is Step + 1,
                scan_for_enemy(Board, R1, C1, DR, DC, NextStep, MidIndex)
            ; I1 \= -1,
                % must be enemy (we do not know player here) — but king_capture_extensions checks ownership
                MidIndex = I1
    )
.

scan_for_enemy(_, _, _, _, _, -1, -1) :- fail.

% enumerates each empty square along diagonal starting at (R,C) and returns one LandingIndex at a time.
collect_landing_squares(Board, R, C, DR, DC, LandingIndex) :-
    in_bounds(R, C),
    rowcol_index(R, C, Index),
    nth0(Index, Board, Piece),
    Piece == 'e',
    (
        LandingIndex = Index
        ; R2 is R + DR, C2 is C + DC,
            collect_landing_squares(Board, R2, C2, DR, DC, LandingIndex)
    )
.

% legal capture moves (all pieces)
legal_capture_moves(Player, Board, MaxCapturesMoves) :-
    all_capture_moves(Player, Board, AllCaps),
    (
        AllCaps == [] 
            -> MaxCapturesMoves = []
            ; maplist(capture_count, AllCaps, Counts),
                max_list(Counts, Max),
                include(has_capture_count(Max), AllCaps, MaxCapturesMoves)
    )
.

capture_count(move(_,_,Captured), N) :- length(Captured, N).

has_capture_count(N, move(_,_,Captured)) :- length(Captured, N).

% --- final public predicates ----------------------------------------------

% If captures exist, return only maximal capture moves; otherwise return all non-capture moves.
legal_moves(Player, Board, Moves) :-
    legal_capture_moves(Player, Board, Caps),
    (
        Caps \= [] 
        -> Moves = Caps
        ; all_non_capture_moves(Player, Board, Moves)
    )
.

% --- minimax algorithm --------------------------------------------------

% --- bew with Alpha-Beta Pruning ------------------------------------------------------

% ==========================================================
%  IMPROVED EVALUATION FUNCTION (Promotion Potential Added) - the closer a normal piece is to the opposite side, the higher its value.
% ==========================================================

% Base piece values
base_piece_value('b', 3).     % Player man
base_piece_value('B', 5).     % Player king
base_piece_value('y', -3).    % AI man (negative from Players perspective)
base_piece_value('Y', -5).    % AI king
base_piece_value('e', 0).

best_move(Board, Depth, BestMove, BestScore) :-
    % Initialize alpha to negative infinity, beta to positive infinity
    NegInf is -100000,
    PosInf is 100000,
    minimax('AI', Board, Depth, NegInf, PosInf, BestMove, BestScore)
.
% -----------------------------------------------------------------------------------------------------------------

% --- bew new ------------------------------------------------------
evaluate_board(Board, Score) :-
    count_pieces(Board, 'y', 0, NormalY),
    count_pieces(Board, 'Y', 0, KingY),
    count_pieces(Board, 'b', 0, NormalB),
    count_pieces(Board, 'B', 0, KingB),
    Score is ((NormalY + 1.5 * KingY) - (NormalB + 1.5 * KingB))
.

count_pieces(Board, Piece, Index, Count) :-
    Index < 64,
    NextIndex is Index + 1,
    count_pieces(Board, Piece, NextIndex, SubCount),
    nth0(Index, Board, P),
    (
        Piece == P
            -> Count is SubCount + 1
            ;  Count is SubCount
    )
.

count_pieces(Board, Piece, Index, 0) :-
    Index >= 64,
    !
.

% Base case: when Depth = 0, evaluate the board
minimax(Player, Board, 0, Alpha, Beta, none, Score) :-
    evaluate_board(Board, Score), 
    !
.

% When there are no moves (terminal position)
minimax(Player, Board, _, Alpha, Beta, none, Score) :-
    legal_moves(Player, Board, Moves),
    Moves == [],
    evaluate_board(Board, Score), 
    !
.

% Special case: only one move at depth 4
minimax(Player, Board, Depth, Alpha, Beta, BestMove, 0) :-
    Depth == 4,
    legal_moves(Player, Board, Moves),
    length(Moves, 1),
    Moves = [BestMove],
    !
.

% Recursive case with Alpha-Beta Pruning: AI (Maximizing player)
minimax('AI', Board, Depth, Alpha, Beta, BestMove, BestScore) :-
    Depth > 0,
    legal_moves('AI', Board, Moves),
    Moves \= [],
    D1 is Depth - 1,
    alpha_beta_max(Moves, Board, D1, Alpha, Beta, none, -100000, BestMove, BestScore)
.

% Recursive case with Alpha-Beta Pruning: Player (Minimizing player)
minimax('Player', Board, Depth, Alpha, Beta, BestMove, BestScore) :-
    Depth > 0,
    legal_moves('Player', Board, Moves),
    Moves \= [],
    D1 is Depth - 1,
    alpha_beta_min(Moves, Board, D1, Alpha, Beta, none, 100000, BestMove, BestScore)
.

% Alpha-Beta for Maximizing Player (AI)
% Base case: no more moves to explore
alpha_beta_max([], _, _, Alpha, Beta, BestMove, BestScore, BestMove, BestScore) :- !.

% Pruning case: Beta cutoff
alpha_beta_max(_, _, _, Alpha, Beta, BestMove, BestScore, BestMove, BestScore) :-
    BestScore >= Beta,
    !
.

% Recursive case: evaluate next move
alpha_beta_max([Move|Moves], Board, Depth, Alpha, Beta, CurrentBest, CurrentScore, BestMove, BestScore) :-
    Move = move(FromIndex, ToIndex, Captured),
    nth0(FromIndex, Board, PlayerPiece), 
    replace_nth0(FromIndex, Board, 'e', B1), 
    replace_nth0(ToIndex, B1, PlayerPiece, B2), 
    remove_captured(B2, Captured, FinalBoard),
    minimax('Player', FinalBoard, Depth, Alpha, Beta, _, Score),
    
    % Update best score and alpha
    (
        Score > CurrentScore
            -> NewBest = Move,
               NewScore = Score,
               NewAlpha is max(Alpha, Score)
            ;  NewBest = CurrentBest,
               NewScore = CurrentScore,
               NewAlpha = Alpha
    ),
    
    % Check for pruning or continue
    (
        NewScore >= Beta
            -> BestMove = NewBest,
               BestScore = NewScore
            ;  alpha_beta_max(Moves, Board, Depth, NewAlpha, Beta, NewBest, NewScore, BestMove, BestScore)
    )
.

% Alpha-Beta for Minimizing Player
% Base case: no more moves to explore
alpha_beta_min([], _, _, Alpha, Beta, BestMove, BestScore, BestMove, BestScore) :- !.

% Pruning case: Alpha cutoff
alpha_beta_min(_, _, _, Alpha, Beta, BestMove, BestScore, BestMove, BestScore) :-
    BestScore =< Alpha,
    !
.

% Recursive case: evaluate next move
alpha_beta_min([Move|Moves], Board, Depth, Alpha, Beta, CurrentBest, CurrentScore, BestMove, BestScore) :-
    Move = move(FromIndex, ToIndex, Captured),
    nth0(FromIndex, Board, PlayerPiece), 
    replace_nth0(FromIndex, Board, 'e', B1), 
    replace_nth0(ToIndex, B1, PlayerPiece, B2), 
    remove_captured(B2, Captured, FinalBoard),
    minimax('AI', FinalBoard, Depth, Alpha, Beta, _, Score),
    
    % Update best score and beta
    (
        Score < CurrentScore
            -> NewBest = Move,
               NewScore = Score,
               NewBeta is min(Beta, Score)
            ;  NewBest = CurrentBest,
               NewScore = CurrentScore,
               NewBeta = Beta
    ),
    
    % Check for pruning or continue
    (
        NewScore =< Alpha
            -> BestMove = NewBest,
               BestScore = NewScore
            ;  alpha_beta_min(Moves, Board, Depth, Alpha, NewBeta, NewBest, NewScore, BestMove, BestScore)
    )
.

remove_captured(Board, [], Board) :- !.
remove_captured(Board, [I|Rest], NewBoard) :-
    replace_nth0(I, Board, 'e', Temp),
    remove_captured(Temp, Rest, NewBoard)
.