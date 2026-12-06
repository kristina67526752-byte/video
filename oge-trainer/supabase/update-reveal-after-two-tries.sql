-- =====================================================================
--  Обновление: правильный ответ и разбор показываются только после
--  верного ответа или второй ошибки.
--  Выполните этот файл в Supabase → SQL Editor → New query → Run.
--  Данные учеников он не трогает, можно запускать повторно.
-- =====================================================================

-- Проверка ответа: сверка на сервере + запись попытки + выдача разбора.
create or replace function public.check_answer(p_task_id text, p_answer text)
returns jsonb language plpgsql security definer set search_path = public as $$
declare
  t        public.tasks;
  v_norm   text;
  v_ok     boolean := false;
  v_score  int := 0;
  v_max    int := 1;
  v_right  text;
  v_items  jsonb := '[]'::jsonb;
  a        text;
  i        int;
  v_wrong  int := 0;
  v_reveal boolean := false;
begin
  if auth.uid() is null then raise exception 'Нужно войти в аккаунт'; end if;
  if p_answer is null or length(trim(p_answer)) = 0 then raise exception 'Пустой ответ'; end if;
  if length(p_answer) > 200 then raise exception 'Слишком длинный ответ'; end if;

  select * into t from public.tasks where id = p_task_id;
  if not found then raise exception 'Задание не найдено'; end if;

  v_norm := public.normalize_answer(p_answer);

  if t.kind = 'matching' then
    v_right := public.normalize_answer(t.answers ->> 0);
    v_max := length(v_right);
    for i in 1 .. v_max loop
      v_items := v_items || to_jsonb(substr(v_norm, i, 1) = substr(v_right, i, 1));
      if substr(v_norm, i, 1) = substr(v_right, i, 1) then v_score := v_score + 1; end if;
    end loop;
    v_ok := v_score = v_max and length(v_norm) = v_max;
  else
    for a in select jsonb_array_elements_text(t.answers) loop
      if public.normalize_answer(a) = v_norm then v_ok := true; end if;
    end loop;
    v_score := case when v_ok then 1 else 0 end;
  end if;

  insert into public.attempts (user_id, task_id, section_id, answer, is_correct, score, max_score)
  values (auth.uid(), t.id, t.section_id, left(trim(p_answer), 200), v_ok, v_score, v_max);

  update public.profiles
     set last_active_at = now(), current_section_id = t.section_id,
         current_passage_id = t.passage_id, current_task_id = t.id
   where id = auth.uid();

  -- Правильный ответ и разбор — только после верного ответа или второй ошибки (преподавателю — всегда).
  select count(*) into v_wrong from public.attempts
   where user_id = auth.uid() and task_id = t.id and not is_correct;
  v_reveal := v_ok or v_wrong >= 2 or public.is_teacher()
              or exists (select 1 from public.attempts where user_id = auth.uid() and task_id = t.id and is_correct);

  return jsonb_build_object('correct', v_ok, 'score', v_score, 'max_score', v_max,
                            'answers', case when v_reveal then t.answers else '[]'::jsonb end,
                            'explanation', case when v_reveal then t.explanation else '' end,
                            'items', v_items, 'revealed', v_reveal);
end;
$$;

-- Разборы для заданий, которые пользователь решил верно или в которых ошибся дважды (преподавателю — любые).
create or replace function public.get_solutions(p_task_ids text[], p_user uuid default null)
returns table (task_id text, answers jsonb, explanation text)
language sql stable security definer set search_path = public as $$
  select t.id, t.answers, t.explanation
    from public.tasks t
   where t.id = any (p_task_ids)
     and (
       public.is_teacher()
       or exists (select 1 from public.attempts a where a.task_id = t.id and a.user_id = auth.uid() and a.is_correct)
       or (select count(*) from public.attempts a where a.task_id = t.id and a.user_id = auth.uid() and not a.is_correct) >= 2
     );
$$;

