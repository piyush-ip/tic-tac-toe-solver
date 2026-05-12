from flask import Flask, render_template, request, jsonify
import math

app = Flask(__name__)

board = [""] * 9
human = "X"
ai = "O"

wins = [
    [0,1,2], [3,4,5], [6,7,8],
    [0,3,6], [1,4,7], [2,5,8],
    [0,4,8], [2,4,6]
]


def check_winner(board):
    for combo in wins:
        a, b, c = combo

        if board[a] != "" and board[a] == board[b] == board[c]:
            return board[a]

    if "" not in board:
        return "Draw"

    return None


def minimax(board, depth, is_maximizing, alpha, beta):

    result = check_winner(board)

    if result == ai:
        return 1
    elif result == human:
        return -1
    elif result == "Draw":
        return 0

    if is_maximizing:
        best_score = -math.inf

        for i in range(9):
            if board[i] == "":
                board[i] = ai

                score = minimax(board, depth + 1, False, alpha, beta)

                board[i] = ""

                best_score = max(best_score, score)

                alpha = max(alpha, best_score)

                if beta <= alpha:
                    break

        return best_score

    else:
        best_score = math.inf

        for i in range(9):
            if board[i] == "":
                board[i] = human

                score = minimax(board, depth + 1, True, alpha, beta)

                board[i] = ""

                best_score = min(best_score, score)

                beta = min(beta, best_score)

                if beta <= alpha:
                    break

        return best_score


def best_move():
    best_score = -math.inf
    move = -1

    for i in range(9):
        if board[i] == "":
            board[i] = ai

            score = minimax(board, 0, False, -math.inf, math.inf)

            board[i] = ""

            if score > best_score:
                best_score = score
                move = i

    return move


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/move', methods=['POST'])
def move():

    data = request.json
    index = data["index"]

    if board[index] == "":

        board[index] = human

        winner = check_winner(board)

        if not winner:

            ai_move = best_move()

            if ai_move != -1:
                board[ai_move] = ai

            winner = check_winner(board)

        return jsonify({
            "board": board,
            "winner": winner
        })

    return jsonify({"error": "Invalid Move"})


@app.route('/reset', methods=['POST'])
def reset():
    global board
    board = [""] * 9
    return jsonify({"message": "Reset Done"})


if __name__ == '__main__':
    app.run(debug=True)