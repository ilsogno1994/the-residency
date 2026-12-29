# Already wired into /test/ (account.js, home.js). To switch it on, fill in test/config.js, then rebuild with cloud/build-test.py so the page picks up the new version.

# How the hooks work
1. Before the game script: `<script>window.CLOUD_CONFIG={url:"",key:"",billy:false}</script>` then `<script src="cloud.js"></script>`.
2. After loadCareer():
   CLOUD.init({getCareer:()=>C, setCareer:c=>{C=Object.assign(DEFAULT(),c);ensureLife();localStorage.setItem(LS,JSON.stringify(C));renderHome();}, blankCareer:DEFAULT, isPlaying:()=>!!(S&&!S.done&&S.J&&S.J.isReal)});
   DEFAULT is a function declaration via const, so pass it as is. If ensureLife() needs C set first, keep this order.
3. End of saveCareer(): CLOUD.save(C);
4. In publishProfile(), before its SOC.ready check: CLOUD.publishProfile({alias:C.alias,rating:djRating(),momentum:djMomentum(),level:lvlOf(C.xp),djscore:(djScore()||{}).overall,sound:soundName(),sets:C.history.length});
5. beginSet(): CLOUD.track("set_started",{venue:S.v.id}); endSet() after C.history.push: CLOUD.track("set_finished",{venue:v.id,score,grade}); if CLOUD.match, CLOUD.submitScore(score).
   lessonDone click: CLOUD.track("lesson_done",{id:l.id}). Also: level_up, venue_unlocked, chapter_reached, badge_earned.
6. Live B2B: list CLOUD.players in studentB2BHTML(); on "match" open the venue's setup; once audio runs, CLOUD.setAudio(A.dest.stream). A.dest is only made while recording, so create it if missing.
   on "audio" with state "tap-needed", show a button that calls CLOUD.resumeAudio().
7. Billy: const a = await CLOUD.askBilly(q, {alias,level,title,djscore,rating,momentum,cash,followers,rep,sound,mode,nextGig,nextLesson,lastFix,recentSets}); if(a==null) use scripted billyAnswer(q).
Events: auth, error, merged, lobby, available, invites, invite, declined, match, turn, peer, audio {state,stream}, message, score, matchEnd, newPassword.
Escape alias, sound and message text with esc() before putting them in the page: they come from other players.

# Supabase setup (owner)
Run schema.sql in the SQL editor. Auth > URL configuration: site and redirect URL = the game's address. Realtime settings: turn off "Allow public access".
Billy: deploy functions/billy with Verify JWT on, then Edge Function Secrets: ANTHROPIC_API_KEY. Then billy:true.
Numbers page in the game: insert into metrics.owners values('<owner email>'); then Account > The numbers.
Welcome email: Auth > Email templates, plus your own SMTP sender (the built-in sender only reaches the project team and is limited).
Metrics: select * from metrics.daily_active | retention | session_length | player_time | funnel | billy_daily;

# Tests
bash test/run_sql.sh; node --test test/billy.test.mjs; python3 test/e2e.py; python3 test/ui.py (two players through the real screens)
