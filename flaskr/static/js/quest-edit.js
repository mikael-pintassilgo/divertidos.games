// Страница редактирования квеста: добавление и удаление блоков загадок и
// заданий. Блоки берутся из <template>, а __KEY__ / __RKEY__ заменяются
// на ключи новых элементов (n1, n2, …), которые сервер понимает как «создать».
(function () {
  'use strict';

  var counter = 0;
  document.querySelectorAll('[name]').forEach(function (element) {
    var match = /^[rc]-n(\d+)-/.exec(element.name);
    if (match) {
      counter = Math.max(counter, parseInt(match[1], 10));
    }
  });

  function instantiate(templateId, replacements) {
    var html = document.getElementById(templateId).innerHTML;
    Object.keys(replacements).forEach(function (placeholder) {
      html = html.split(placeholder).join(replacements[placeholder]);
    });
    var holder = document.createElement('div');
    holder.innerHTML = html.trim();
    return holder.firstElementChild;
  }

  document.addEventListener('click', function (event) {
    var add = event.target.closest('[data-add]');
    if (add) {
      counter += 1;
      var key = 'n' + counter;
      var block;
      if (add.dataset.add === 'riddle') {
        block = instantiate('tpl-riddle', { '__KEY__': key });
        document.getElementById('riddles').appendChild(block);
      } else {
        var riddleKey = add.dataset.riddle;
        block = instantiate('tpl-challenge', {
          '__KEY__': key,
          '__RKEY__': riddleKey
        });
        document
          .querySelector('[data-challenges="' + riddleKey + '"]')
          .appendChild(block);
      }
      var first = block.querySelector('textarea, input:not([type=hidden])');
      if (first) {
        first.focus();
      }
      return;
    }

    var remove = event.target.closest('[data-remove]');
    if (remove) {
      remove.closest('[data-block]').remove();
    }
  });

  // Удаление необратимо — переспрашиваем.
  var form = document.getElementById('quest-edit-form');
  if (form) {
    form.addEventListener('submit', function (event) {
      var marked = form.querySelectorAll('[data-delete]:checked').length;
      if (marked && !window.confirm(
        'Delete ' + marked + ' item(s) marked for deletion? This cannot be undone.'
      )) {
        event.preventDefault();
      }
    });
  }
})();
