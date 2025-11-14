let words = [];
let currentIndex = 0;
let score = 0;

async function loadLevel(level) {
  const res = await fetch(`data/hsk${level}.json`);
  words = await res.json();
}

function shuffle(array) {
  for (let i = array.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [array[i], array[j]] = [array[j], array[i]];
  }
}

function showQuestion() {
  document.getElementById("result").textContent = "";
  document.getElementById("next-btn").style.display = "none";

  const word = words[currentIndex];
  document.getElementById("progress").textContent =
    `ข้อที่ ${currentIndex + 1} / ${words.length}`;
  document.getElementById("hanzi").textContent = word.hanzi;
  document.getElementById("pinyin").textContent = word.pinyin;
  document.getElementById("meaning-th").textContent = word.th;

  const choicesDiv = document.getElementById("choices");
  choicesDiv.innerHTML = "";

  const shuffled = [...word.choices];
  shuffle(shuffled);

  shuffled.forEach(choice => {
    const btn = document.createElement("button");
    btn.textContent = choice;
    btn.style.margin = "5px";
    btn.onclick = () => checkAnswer(choice, word.answer, btn);
    choicesDiv.appendChild(btn);
  });
}

function checkAnswer(choice, answer) {
  const result = document.getElementById("result");
  if (choice === answer) {
    result.textContent = "✅ ถูกต้อง!";
    score++;
  } else {
    result.textContent = `❌ ผิด คำตอบที่ถูกคือ: ${answer}`;
  }

  document.querySelectorAll("#choices button").forEach(b => b.disabled = true);
  document.getElementById("next-btn").style.display = "inline-block";
}

function nextQuestion() {
  currentIndex++;
  if (currentIndex < words.length) {
    showQuestion();
  } else {
    document.getElementById("quiz").innerHTML =
      `<h2>จบแล้ว! ได้คะแนน ${score} / ${words.length}</h2>`;
  }
}

document.getElementById("start-btn").onclick = async () => {
  const level = document.getElementById("level-select").value;
  await loadLevel(level);
  shuffle(words);          // สุ่มลำดับข้อ
  currentIndex = 0;
  score = 0;
  document.getElementById("quiz").style.display = "block";
  showQuestion();
};

document.getElementById("next-btn").onclick = nextQuestion;
