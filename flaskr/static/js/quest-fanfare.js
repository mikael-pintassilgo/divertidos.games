// Фанфары при завершении квеста. Звук синтезируется в браузере
// (Web Audio API), отдельный аудиофайл не нужен.
//
// Браузеры иногда запрещают автозапуск звука без действия пользователя,
// поэтому на странице есть кнопка #fanfare-button, которая играет
// фанфары по нажатию.
(function () {
  'use strict';

  // [частота Гц, начало с, длительность с]
  var MELODY = [
    [523.25, 0.00, 0.14], [523.25, 0.18, 0.14], [523.25, 0.36, 0.14],
    [659.25, 0.54, 0.38], [523.25, 0.98, 0.20], [659.25, 1.22, 0.20],
    [783.99, 1.46, 0.95]
  ];

  var context = null;

  function getContext() {
    var AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) {
      return null;
    }
    if (!context) {
      context = new AudioContextClass();
    }
    return context;
  }

  function playNote(ctx, frequency, start, duration) {
    var gain = ctx.createGain();
    var filter = ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 2400;

    // Резкая атака и плавное затухание, как у трубы.
    var begin = ctx.currentTime + start;
    gain.gain.setValueAtTime(0.0001, begin);
    gain.gain.exponentialRampToValueAtTime(0.25, begin + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, begin + duration + 0.25);

    [[frequency, 'sawtooth', 1], [frequency / 2, 'square', 0.4]].forEach(
      function (voice) {
        var oscillator = ctx.createOscillator();
        var level = ctx.createGain();
        level.gain.value = voice[2];
        oscillator.type = voice[1];
        oscillator.frequency.value = voice[0];
        oscillator.connect(level);
        level.connect(filter);
        oscillator.start(begin);
        oscillator.stop(begin + duration + 0.3);
      }
    );
    filter.connect(gain);
    gain.connect(ctx.destination);
  }

  // auto = true — попытка автозапуска при открытии страницы: играем только
  // если браузер сразу разрешил звук. Иначе ждём нажатия на кнопку,
  // чтобы фанфары не сработали неожиданно позже и не прозвучали дважды.
  function playFanfare(auto) {
    var ctx = getContext();
    if (!ctx) {
      return;
    }
    var play = function () {
      MELODY.forEach(function (note) {
        playNote(ctx, note[0], note[1], note[2]);
      });
    };
    if (ctx.state === 'running') {
      play();
    } else if (!auto) {
      ctx.resume().then(play).catch(function () {});
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    var button = document.getElementById('fanfare-button');
    if (button) {
      button.addEventListener('click', function () {
        playFanfare(false);
      });
    }
    try {
      playFanfare(true);
    } catch (error) {
      // Автозапуск не удался — остаётся кнопка.
    }
  });
})();
