# Hub essays, institutional page copy, and the homepage guides block.
# Institutional pages use the brand name only. Legal pages that already name the
# operating company keep that existing language in build.py.

import html as _html

def shot(slug, alt, caption, prefix=""):
    alt_e = _html.escape(alt, quote=True)
    return (
        f'<figure class="inl"><img src="{prefix}img/{slug}-1200.webp" '
        f'srcset="{prefix}img/{slug}-600.webp 600w, {prefix}img/{slug}-1200.webp 1200w" '
        f'sizes="(max-width:760px) 100vw, 720px" width="1200" height="630" alt="{alt_e}" '
        f'loading="lazy" decoding="async"><figcaption>{caption} '
        f'<a class="src" href="{prefix}image-policy/">AI-generated image</a>.</figcaption></figure>'
    )

HUB_ESSAYS = {}

HUB_ESSAYS["unitree"] = """
<p>If you need a dollar figure, start with the product pages, not the videos. Our price comparison records the G1 from $13,500 and the H2 at $29,900, both before tax and shipping, with the EDU variants as contact sales rather than a fixed tag. The hub notes from a 21 November 2026 check of those same pages add the body sizes: G1 at 1,320 mm and about 35 kg, H2 at 1,820 mm and about 70 kg, with about two hours and about three hours of battery, and a footnote that parameters move with the setup. The G1 is also the body labs keep publishing on, from ETH Zurich's ladder work to later Apple, Movens and NVIDIA MotionBricks pieces. A paper that uses a G1 is not, by itself, a story about China's industry.</p>
<p>The H2-X is a different file. The October video and an eight hour figure travelled faster than any price, and the outlets we read said Unitree had not said whether the demos were autonomous, remote controlled or pre programmed. TechRadar's account has been read as standing time. Days later an H2-X lost a lower leg landing a side flip in Hangzhou, and TechNode reported no company explanation. Read the spec page, the video and the fall separately.</p>
<p>The store story is Føtex in Lyngby: Unitree hardware, HIVE software, shelves after closing, a commercial target of early 2027 and a chain wide estimate of up to five years. Wang Xingxing's Rehearsal keynote and the GPT-6 painting remark are CEO sentences without a published result. They belong on this page. They do not belong in a cell next to the G1's 23 degrees of freedom. Joyson's compute backpack is a supplier delivery that "significantly extends" runtime and gives no minutes.</p>
"""

HUB_ESSAYS["figure"] = """
<p>Figure still does not publish a sale price. The price comparison says Figure 03 units have gone to the company's own programmes and to enterprise customers, not to an order page, and Figure 04 has no public spec sheet or price even after Brett Adcock said, in an all hands recording, that the design was locked. That recording, as Humanoids Daily and TechRadar relayed it, also put actuators in the test lab, ten battery packs brought up the week before, the hand on a fourth iteration, and a claim that the company built its 1,000th Figure 03 over the summer. Treat the thousand as his number.</p>
<p>The treadmill post is easier to misuse. Adcock said a Figure 03 walked 348 miles and about 1.2 million steps over nine days. Interesting Engineering's time lapse shows a power cable. Both that outlet and TechRepublic say not to treat the run as nine days on one charge, and they say it is unclear whether one robot did all of it without a stop. A later reply, that the plan is to keep running F.03 rather than scrap it when a successor arrives, does not confirm a successor. The "Figure 4" in that exchange was the follower's phrase. If you are asking whether a robot on your floor gets parts next year, the reply is a sentence of intent, not a service policy.</p>
<p>Helix and the Index video count live in the design lock story. Start there for data. Start with the treadmill for endurance, and keep the cable in the sentence. They are not one test.</p>
"""

HUB_ESSAYS["agility-robotics"] = """
<p>Two Agility facts get fused in headlines. One is a robot that has already moved totes. Agility says Digit has moved more than 100,000 of them at GXO's Flowery Branch site under an agreement that began in June 2024, and GXO plans Statesville, North Carolina, and Lebanon, Tennessee, from early 2027, starting on Digit 4. The other is a calendar for Digit 5: a Nyobolt pack rated at 90 minutes of run and a 9 minute charge, with early access aimed at the first half of 2027. AGCO's Hesston agreement is a pilot from 2027, which is not a robot on that floor today. The new GXO sites came without a robot count.</p>
<p>The listing is a third document. Agility said common stock began trading as AGLT on 5 November 2026 after the Churchill Capital Corp XI combination, and that the combination and related financings were about $465 million in gross capital before expenses. That is the company's account. It is not a forecast from us, and nothing on this page is investment advice. The company has also described more than $300 million in committed Digit 5 orders as potential multi year value, not current revenue, without naming the buyers.</p>
<p>Jonathan Hurst's GeekWire conversation, which Agility pointed to on X, is about running a balancing robot outside a fence. The post does not announce a certificate. The standards vocabulary is in our safety rated stops explainer. The interview is an interview.</p>
"""

HUB_ESSAYS["nvidia"] = """
<p>NVIDIA does not, in our coverage, sell a humanoid the way Unitree sells a G1. It sells a stack that other people bolt to bodies, and it occasionally stands next to a reference body. GR00T is the model family: a slower vision language planner and a faster action model, with a developer page that listed GR00T 1.7 when we wrote the explainer, a commercial licence, and a stated path onto Jetson Thor. Check the version before you pin it. Isaac Lab, Halos and the Berlin platform release are the surrounding tools. The Agile ONE SN, 1.40 metres, 40 kg, 31 degrees of freedom, is described as a research platform aimed at early 2027, not as a shift worker you can roster.</p>
<p>SOMA Retargeter v0.2 is upstream of that. It maps human motion onto five named robots, Unitree G1 and H2 among them, and writes a trajectory file. It does not walk the machine. Foxconn is the factory sentence: more than 10 wheeled humanoids in internal use in Texas, with models FII says are based on GR00T. Wheeled, internal, and a floor of 10. That is not a building full of Agile ONE SN units, and it is not a price.</p>
<p>When a story on this hub is really about a lab method that happens to mention NVIDIA hardware, the research hub may be the better shelf. This page is for the platform and the companies building on it.</p>
"""

HUB_ESSAYS["china"] = """
<p>This hub is China's humanoid industry as companies and officials have described it, not every foreign lab that bought a G1. A paper from Zurich or California that uses Unitree hardware stays off this shelf on purpose. The production claim to read first is the industry ministry official's, via the State Council Information Office: more than 100,000 humanoids expected to be built in 2026, more than 400 models by the end of June, output already above 40,000, and the first national humanoid standards taking effect on 1 April 2027. Those are official expectations and counts as reported. They are not a plant you can tour from the press conference.</p>
<p>Under that, the documents get local. Unitree publishes prices. Schaeffler says six humanoids in Taicang assemble actuators for other humanoids, and ROKAE says five Helios work on that site and that it has delivered 10,000 arms. Don't add those counts. Foxconn's Texas machines are wheeled and internal. Topstar unveiled Star at 172 cm and 72 kg with 10 kg arms and no named customer. UBTech shows up both as a factory supplier and as the technology behind Xinhua's news anchor demo, which is a stage reading, not a logistics lane.</p>
<p>Funding items, including rounds reported for Noetix, MoSense and others, are company or outlet statements. A reported confidential Hong Kong filing is not a prospectus. None of it is investment advice.</p>
"""

HUB_ESSAYS["south-korea"] = """
<p>Two Korean stories from the same season get flattened into "Korea cleared humanoids." They are different documents. In October, Seoul Economic Daily reported a regulatory sandbox exemption for Robros: 20 bipedal robots, near people, at Nepes, Sungwoo Hitech, HD Hyundai Samho and Delivery Lab, with tasks from wiping contaminants to moving refrigerated packs. The old rules treated industrial robots as stationary and wanted fences. The exemption is conditional, for this project, and the data is supposed to inform later standards. It is not a general repeal. We took a broader claim off that story because the source did not support it.</p>
<p>In November, LG signed a memorandum with the Korea Robot Industry Association to help write safety and quality tests, and to pursue pilot certifications for robots including CLOiD. Pursue is the verb. The certificate is not in the story. LG's own biped, based on NVIDIA reference technology, was described with an unveil target in the first quarter of 2027. A target plus a memo about future tests is not Robros's already granted permission.</p>
<p>Samsung's robotics division, the five finger hand work, and Chinese makers asking for Korean factory trials sit here because the reporting is about Korea as a place to build or to test. A Chinese company's home market story does not move onto this page just because someone mentioned a standard.</p>
"""

HUB_ESSAYS["europe"] = """
<p>Europe, on this site, is a set of plants and labs rather than a single programme. Germany is the densest. NEURA's 4NE1 work and the Munich robot gym plans are company statements about a product and a training site. Agile Robots shows up both as a German humanoid firm and as the partner on NVIDIA's Agile ONE SN reference body, and with Audi on a parts sequencing trial aimed at Ingolstadt. Schaeffler's actuator line is in Taicang, which we file with the China hub even though Schaeffler is German. The corporate home and the factory address are allowed to be in different countries. Follow the address if you care where the robots stand.</p>
<p>Denmark is the retail outlier: Føtex and HIVE, Unitree bodies, overnight restocking in Lyngby, teleoperation for the training data, a vendor target of early 2027 and an operator estimate of up to five years for the whole chain. Switzerland is ETH Zurich's ladder and contact planning work on a G1, a research result from the authors, not a product launch. The UK and Italy show up as startup and data factory items, Machenta and Generative Bionics among them, and those pieces should be read as what the companies announced.</p>
<p>If a story is only "a European founder raised money," it may live on the funding hub instead. This page is for the place the robot, or the lab, actually is.</p>
"""

HUB_ESSAYS["research"] = """
<p>A research story on this site is allowed to contain a spectacular ratio, and it is required to keep the authors' caveat in the same paragraph. SuperMimic is the template. Berkeley researchers report a humanoid controller trained in about three hours on one GPU, against a baseline they say took seven days on 128 GPUs, on a library of 129,514 motions, with a policy they say runs on a physical G1. They also say the hardware did not match, the data volume did not match, and the failure count is coverage of training motions, not a test of new ones. If we ever print the ratio without that sentence, the page has failed.</p>
<p>Other pieces here are methods you can look up: whole body control, balance as a contact constraint, vision language action models, SOMA's trajectory files, teleoperation as a way to get demonstrations. NVIDIA's GR00T write ups sit on the NVIDIA hub as well, because a model release and a lab paper are neighbours, not twins. A keynote about a self improving loop with no code and no result, Unitree's Rehearsal talk, is news about a plan. It is not filed as if it were SuperMimic.</p>
<p>We do not replicate the experiments. The byline on the numbers stays with the authors. The <a href="../guides/how-a-humanoid-robot-works.html">works guide</a> is the plain language version of the physics these papers assume.</p>
"""

HUB_ESSAYS["deployments"] = """
<p>A deployment, for this page, means someone has named a place and a task, or has clearly said they have not started yet. Flowery Branch is the past tense case: Digit moving totes since June 2024, more than 100,000 totes by Agility's count, and no outside audit of that count in the release. Hesston is the future tense case: a signed AGCO pilot from 2027. Lyngby is a night shift in one supermarket, teleoperated, with two calendars in the same interview. Taicang is six humanoids on Schaeffler's own actuator line, and a separate ROKAE count of five Helios that we will not add to the six. Foxconn is more than 10 wheeled machines in Texas, internal use, no task list precise enough to film.</p>
<p>Announcements that fail the place test stay off the tracker even if they are real news. An unveil with a height and no customer, a letter of intent that says "up to" and "if," a security post with no campus, a trade show exhibitor list. The <a href="../humanoid-robot-deployment-tracker.html">tracker</a> is the table. This hub is every story the deployment net caught, including ones that are still plans. The <a href="../guides/how-to-read-a-humanoid-pilot-announcement.html">pilot guide</a> is the reading method, with those sites as the worked examples.</p>
<p>Status language on the tracker is the source's language. A company target is not rewritten as a result.</p>
"""

HUB_ESSAYS["funding-policy"] = """
<p>Money stories and rule stories share a bad habit: a headline that sounds like an outcome. A round "led by" a named firm, in the copy we see most often, is the company's release or a trade paper's account of it. Minerva's about $10 million pre seed is Minerva's October release, approximate, with General Catalyst at the front and no named pilot site. MoSense's around RMB 100 million is STAR Market Daily and TechNode, five months after founding, with the robot makers it says it works with left unnamed. Noetix's Hong Kong listing is Bloomberg via TechNode, described as confidential and not final, and the company had not confirmed the filing in the sources we reviewed. A reported filing is not a prospectus. None of these pages is investment advice.</p>
<p>The policy side is more concrete when a state names a project. Robros received a sandbox exemption for 20 robots at four Korean firms, not a new general law. LG's memorandum is an agreement to help write tests, not a certificate. The US Section 232 proclamation we covered named humanoid robots among advanced machines and ordered talks. It did not, in that document, impose a new tariff. China's national humanoid standards, reported for 1 April 2027, are a calendar, and the 100,000 unit production expectation is an official's statement.</p>
<p>If you want the operating picture instead of the round, use the deployments hub. If you want the price a buyer can see without a term sheet, use the price comparison. This page is the announcements about capital and rules.</p>
"""

TOPICS_INTRO = """
<p>These hubs are shelves, not a ranking. A story lands on a shelf when the company or the place is actually the subject. A Zurich lab that borrowed a Unitree G1 does not become a China industry story. A German firm's factory in Taicang can sit with China because that is the address of the robots, while the company's other European work stays here under Europe. Funding and deployments overlap in the real world and are split on this site so a letter of intent is not filed as if the robots were already on the floor.</p>
<p>If you want a method rather than a news list, three guides sit beside the shelves. <a href="../guides/how-a-humanoid-robot-works.html">How a humanoid walks, grips and stays upright</a> uses the published joint counts, battery figures and the balance constraints. <a href="../guides/humanoid-makers-what-they-have-published.html">What the makers have published</a> sorts price pages, named customers and executive targets into different piles. <a href="../guides/how-to-read-a-humanoid-pilot-announcement.html">How to read a pilot announcement</a> is the checklist, with Flowery Branch, Lyngby, Hesston and Taicang as the examples. The <a href="../humanoid-robot-deployment-tracker.html">deployment tracker</a> is the table those examples come from.</p>
<p>Each hub intro below is a reading note for that shelf. The sources for any factual claim live on the story, not in the hub list. Company targets stay labelled as targets.</p>
""" + shot(
    "unitree-g1-vs-h1-specs-compared",
    "Low-angle shot of humanoid robot legs climbing concrete stairs",
    "Generic legs on stairs, not a specific company's robot.",
    "../",
)

HOME_GUIDES = """
<section class="sec" id="guides"><div class="w prose"><h2 class="sh">Start with a guide</h2>
<p>The news list below is the daily record. If you want the background that makes a single announcement readable, three longer pages are a better first stop. <a href="guides/how-a-humanoid-robot-works.html">How a humanoid walks, grips and stays upright</a> stays with published joint counts, the reason a foot cannot pull on the floor, and the battery figures companies have actually printed. <a href="guides/humanoid-makers-what-they-have-published.html">Prices, pilots and targets</a> separates a Unitree page with a dollar figure from a Digit site that has already moved totes, and from a CEO talking about 2027. <a href="guides/how-to-read-a-humanoid-pilot-announcement.html">How to read a pilot announcement</a> is the place, the task, the count and the clock, worked through Flowery Branch, Lyngby, Hesston and Taicang.</p>
<p>The <a href="humanoid-robot-deployment-tracker.html">deployment tracker</a> is the table. The <a href="news/humanoid-robot-prices-compared-2026.html">price comparison</a> is dated, and the date is the point.</p>
</div></section>
"""

def about_html(name):
    return f"""<h1>About {name}</h1>
{shot("bipedal-balance-basics", "Engineer from behind adjusting a humanoid robot on a lab test stand", "A lab scene we generated for the site. It is not a portrait of anyone on this desk, and it is not a specific robot.")}
<p>{name} is a specialist news site about humanoid robots. The useful reader is impatient in a particular way. They have already seen the clip, and they want the sentence the clip left out: who said it, what was actually measured, and which number is missing. That reader might be comparing a pilot for a warehouse, following the same G1 through a stack of lab papers, or trying to tell a trade fair remark from a spec sheet. The site is built for that second reading.</p>
<p>We are not a robot vendor, a broker or a fund. We do not sell machines, and we do not tell you to buy or sell a stock. Stories about rounds and listings report what was announced. The disclaimer on those pieces, and the <a href="disclaimer.html">disclaimer page</a>, say that in shorter form.</p>
<h2>Who the desk is</h2>
<p class="byline">By <a rel="author" href="about.html">{name} Staff</a></p>
<p>{name} Staff is the byline on every story. It is the editorial desk, not a personal biography. We do not publish staff profiles or personal credentials. The name on the work is the publication. If you need a person to argue with, use the <a href="contact.html">contact form</a>. A correction does not need a biography. It needs the sentence and a source.</p>
<h2>How a story gets its facts</h2>
<p>The rule is dull, and it is the whole job. Open the source. Prefer the company's own page, the paper, the filing or the regulator, and use a reputable outlet when the primary document is a speech we did not attend. Write the claim in our words. Attribute it. If the number exists only as a founder's aside, the story says it is the founder's aside. If we cannot find the number, it does not go in, including when a rounder story would be more satisfying.</p>
<p>A concrete example is the Unitree H2-X that lost a lower leg in Hangzhou. TechNode described the landing, the mat and the detached leg, and reported that the company had not explained it. We did not add a cause. Another is Figure's treadmill mileage. The CEO gave 348 miles. The time lapse showed a power cable. The story keeps the cable, because the cable changes what the mileage means. A third is a Korean sandbox decision that let one company field 20 robots. An early draft implied a broader rule change. The source did not say that, so the sentence came out, and the <a href="corrections.html">corrections log</a> says so.</p>
<p>Company pages move. The Unitree prices in our comparison are dated 2 November 2026, and a later check of the same pages is dated in the Unitree hub notes. If you are about to pay, reopen the manufacturer's page. If our sentence and the page we cited no longer match, tell us. That is a correction, not a favour.</p>
<h2>What we will not smooth over</h2>
<p>Pilot language is where humanoid coverage goes soft, so the long <a href="guides/how-to-read-a-humanoid-pilot-announcement.html">pilot guide</a> is picky about verbs. "Has moved totes since June 2024" and "pilot expected in 2027" can share a press release. We try to keep both tenses. A letter of intent that says "up to" and "if" stays conditional. An exhibitor list stays an exhibitor list. National production targets stay in the mouth of the official who gave them.</p>
<p>The same instinct applies to spec sheets. A degree of freedom count without the hands included, a lift figure that drops the sustained number, a battery adjective with no minutes: the <a href="guides/how-a-humanoid-robot-works.html">works guide</a> is there so a news brief can point at the definition instead of reinventing it badly in paragraph three.</p>
<h2>How often the file changes</h2>
<p>News runs when there is a document worth reporting. Some days that is several stories. Some days it is none. We do not keep a quota that would force a thin rewrite of someone else's headline. Evergreen guides and explainers carry a last updated date. That date moves when the words change. It does not mean we rechecked every manufacturer's page that morning. When a sentence depends on a check, the sentence should carry the check's date, the way the price comparison does.</p>
<p>Factual mistakes are edited in the article. The last updated line moves. Significant fixes, a wrong number, a wrong date, a claim the source did not make, are also listed on the corrections page with the date and what changed. Small wording edits may not get their own log line. If you cannot tell what changed, ask.</p>
<h2>Pictures</h2>
<p>The photographs on {name} are generated. They are labelled, and the label links to the <a href="image-policy/">image policy</a>. They are not pictures of the event, the factory or the robot in the story. We would rather show a generic scene with an honest caption than a real photo we do not have rights to, presented as if we had stood there. If you need the machine, follow the source links.</p>
<h2>How we pay for the site, and how to reach us</h2>
<p>Ownership and the formal terms sit on the <a href="terms.html">terms page</a> and the <a href="privacy.html">privacy page</a>. Editorial rules sit on the <a href="standards.html">editorial policy</a>. We are not affiliated with the companies in the stories unless a piece says so. Tips, corrections and questions go through the contact form. A public issue tracker is linked there for people who prefer a thread. Please don't put someone else's private information in a public issue.</p>
<p>If you only have time for the background, use the three guides linked from the <a href="./">home page</a>, then the <a href="humanoid-robot-deployment-tracker.html">tracker</a>. The news is the daily layer on top of that.</p>
"""

def standards_html(name):
    return f"""<h1>Editorial policy</h1>
{shot("how-humanoid-robots-learn-teleoperation-simulation", "Engineer seen from behind adjusting a humanoid robot on a lab test stand", "Generated lab scene. Not a photo of our desk or of a company named in a story.")}
<p>This is how {name} decides what goes in a story. It is a newsroom policy, written so a reader can check us against it. It is not a ethics poster. If a story breaks one of these rules, the fix belongs in the article and, when the error is significant, on the <a href="corrections.html">corrections</a> page.</p>
<h2>The source has to exist, and we have to have opened it</h2>
<p>Every factual claim needs a named, linkable source at the bottom of the piece. A company announcement, a regulator or government release, a filing, a paper, or a reputable outlet that was itself in the room or on the document. We prefer the primary page. When the only record of a speech is a newspaper account, we say so, and we do not pretend we heard the speech.</p>
<p>Search snippets are not a source. If we cannot open the page, the fact stays out. That includes prices, dates, "world's first" labels, and quotes. One short quotation, on the order of a few words to a short sentence, is enough. The rest is paraphrase, attributed. "According to the company," "X said," "the paper reports."</p>
<h2>Company voice and our voice</h2>
<p>A release is the company describing itself. We mark that. Agility's 90 minute Digit 5 runtime is Agility's figure, from Agility's Nyobolt announcement, not a stopwatch we held. Schaeffler's 400 million euro order intake is Schaeffler's. Musk's end of 2027 line for outside Optimus deliveries is what Electrek reported from the earnings call, and the story says the dates are targets. We do not upgrade a target to a plan we are vouching for, and we do not downgrade it to a joke. It remains a target with a speaker.</p>
<p>Something is described as checked by someone else only when a source we cite is that someone else. A second outlet repeating the company's release is not an independent test. Two headlines about one press release are still one press release.</p>
<h2>Headlines</h2>
<p>The headline should be true if the reader stops there, and it should not be truer than the text. "Targets end of 2027" is allowed when the call used target language. "Will ship in 2027" is not, unless a source used that certainty and we are clearly quoting it. A reported confidential filing stays "reported." We do not put "confirms" in a headline when the company has not confirmed it. Superlatives that appear in a headline are the speaker's, or they come out.</p>
<h2>Analysis is labelled, and it is optional</h2>
<p>A reported fact and a desk opinion do not share a sentence. When we add a judgment, it goes in the analysis block, or it is obviously a reading aid on a guide ("don't add these two robot counts") that does not invent a new fact. Guides and explainers are allowed to tell you how to read a spec. They are not allowed to smuggle in a number that the news side could not source.</p>
<p>We do not state or imply wrongdoing by a named person or company unless an authoritative source says it, and then we attribute it. We do not speculate about a person's motives. A robot falling in public is a description of a fall. It is not a character study of the founder.</p>
<h2>Corrections and updates</h2>
<p>Each article shows when it was published and when it was last updated. The updated date changes when we change the article. Evergreen pages work the same way. A date at the top of a guide means the prose changed. It does not silently revalidate every spec on the internet.</p>
<p>If a claim cannot be tied to the cited source, we soften it or cut it. Significant corrections are logged with the date and the change. The October note on the Korean sandbox story is the model: we had implied a broader first, the source did not say it, the sentence was removed, the log says so. Typos that do not change a fact may be fixed without a log line.</p>
<p>Anyone can report an error. The <a href="contact.html">contact page</a> says what to include: the link, the sentence, and a source that supports the fix. We would rather get a blunt note with a URL than a vague complaint. Public issues are fine for corrections too. They are a bad place for personal data.</p>
<h2>Pictures</h2>
<p>Images are generated photoreal scenes unless a caption says otherwise. The words "AI-generated image" link to the <a href="image-policy/">image policy</a>. A picture is not evidence. If the story is about a specific robot, the picture is not that robot, and the caption should not let you think it is. We do not use a generated image of a real, identifiable person.</p>
<h2>Advice, affiliation, and the desk</h2>
<p>Nothing here is investment, legal, medical or other professional advice. Funding stories are reports of announcements. Safety explainers describe published standards in general terms. They are not a risk assessment for your cell.</p>
<p>Stories are bylined {name} Staff. That byline links here and to the <a href="about.html">about page</a>. It is not a personal credential. {name} is not affiliated with the companies it covers unless a story says so. Who operates the site is stated on the <a href="terms.html">terms</a> page.</p>
<p><em>Last updated: 9 December 2026.</em></p>
"""

def contact_html(name, form, contact_block):
    return f"""<h1>Contact</h1>
{shot("safety-rated-robot-stops", "Row of partly built humanoid robots on an assembly line", "Generated factory scene. Not a photo of a newsroom or of a reader.")}
<p>{name} reads the form on this page. There is no public email address on the site. That is deliberate: we are not publishing a placeholder inbox. If you need a reply, use the form. If you would rather have a public thread, the issue tracker is below the form. We answer when a response is actually needed. We do not promise a clock.</p>
<p>A lot of notes we get are already answered on a guide. Battery figures companies have printed are in <a href="guides/how-a-humanoid-robot-works.html">how a humanoid works</a>. Who has a price, and who only has a target, is in <a href="guides/humanoid-makers-what-they-have-published.html">what the makers have published</a>. If the question is whether a press release means the robot is on the floor, read <a href="guides/how-to-read-a-humanoid-pilot-announcement.html">how to read a pilot announcement</a> before you write. If you still think we have a fact wrong, the form is the right place, and the source link is the part that helps.</p>
<h2>What gets a useful reply</h2>
<p>A correction is the message we can act on fastest. Send the article link, the sentence you think is wrong, and a source we can open that supports the change. "Your Tesla date is off" is a start. The Electrek URL, or whichever document you are looking at, is the part that lets us fix it the same day. Significant fixes are logged on the <a href="corrections.html">corrections</a> page. The policy for what counts is on the <a href="standards.html">editorial policy</a>.</p>
<p>A tip needs the same bones. What happened, when, who said it, and a link or a document. A screenshot of a headline with no underlying page is hard to use. We would rather see the company release than a retelling of it. Please don't send information you are not allowed to share, and don't send someone else's private data.</p>
<p>Questions about a story, a missing pilot, or a spec page we should recheck are welcome. So are notes that a guide has gone stale because a manufacturer changed a figure. Name the page and the figure.</p>
<h2>What we will not do from this form</h2>
<p>We don't place ads for you, sell you a mention, or remove a sourced fact because it is awkward for the company in it. If the fact is wrong, we correct it. If the fact is right and unwelcome, it stays, with the attribution intact. We also don't give personalised advice about buying a robot, hiring a lawyer, or trading a stock. The site explains public claims. Your decision sits outside it.</p>
<p>Commercial reuse beyond a short quote with credit is a terms question. The <a href="terms.html">terms</a> say what the default is. Write if you want to ask about something larger, and don't assume a yes.</p>
{form}
<h2>Public issue tracker</h2>
{contact_block}
<p>For a correction filed in public, include the article link, the sentence, and a source. Leave out private personal information. A public thread is a poor place for a phone number, an address, or a customer's confidential deployment that is not already public.</p>
<p>The <a href="privacy.html">privacy policy</a> explains what the form does with your name, email and message. Short version: they go to the site owner so we can respond, via the form service named on that page. They are not a mailing list.</p>
"""

PRIVACY_MORE = """
<h2>Accounts, newsletters, and what we do not run</h2>
<p>You do not create an account to read Humanoid News. There is no subscriber database, no comment section, and no newsletter signup on this site. If that changes, this policy will change in the same edit, and the date below will move. Until then, the personal information we handle on purpose is what you type into the contact form: a name, an email address and a message, plus whatever you choose to put in that message.</p>
<p>The form includes a hidden field meant to catch automated spam. Leave it empty. Messages go through FormSubmit.co to the site owner. We keep them to answer, and to follow up if you asked for a correction and we need to check a detail. We do not sell contact messages, and we do not add you to a marketing list because you wrote in.</p>
<h2>How long, and how to ask for deletion</h2>
<p>There is no self serve dashboard, because there is no account. If you want the message you sent deleted, or you want to know what we still have from you, use the <a href="contact.html">contact page</a> and say so. Include enough detail that we can find the right message, such as the approximate date and the address you wrote from. We will not ask you to send extra copies of identity documents through the form.</p>
<h2>Children</h2>
<p>The site is written for a general adult reader of technology news. We do not knowingly ask children to contact us. If a message tells us it includes a child's personal information, we will delete that content rather than keep it for correspondence. This is a description of our practice, not legal advice to parents or schools.</p>
<h2>What this policy is for</h2>
<p>It explains our own handling of information on this site. It does not make us your lawyer, your broker, or the privacy contact for any robot company we write about. Those companies have their own pages. The advertising and analytics sections above are the operative description of cookies and similar tools. Read them if you want the vendor names and the opt out links. We do not run a second consent banner of our own. The choice for Google tags is the one those sections describe.</p>
<p><em>Policy text expanded 9 December 2026. The analytics, advertising and contact form descriptions above were already in effect and were not rewritten in that edit.</em></p>
"""

def corrections_html(name, contact_block, clog):
    return f"""<h1>Corrections</h1>
{shot("boston-dynamics-electric-atlas-explained", "Two humanoid robots at a car-parts assembly station with sparks", "Generated assembly scene. Not a photo of a correction, a factory, or a named robot.")}
<p>{name} gets facts wrong sometimes. The remedy is to change the article, move the last updated date, and, when the mistake would change what a careful reader believed, write it down here. A quiet edit of a wrong number is not good enough. The reader who bookmarked yesterday's version should be able to see that the file moved.</p>
<h2>What we change in the story</h2>
<p>A factual error is corrected in the article once we can verify the fix against a source we can open. The last updated line changes. If the error was a number, a date, a name, or a claim the cited source does not make, we also add a line to the log below. The line says the date, the article, and what changed. It is written in ordinary language, not as a riddle.</p>
<p>If we cannot verify a claim against the source we cited, we soften it or remove it. That includes sentences that were directionally familiar and still unsourced. "One of the first anywhere" is the kind of phrase that dies in that test, unless a source actually surveyed everywhere. An early version of the Korean sandbox story carried a broader claim than Seoul Economic Daily's article supported. We cut it and logged the cut. The story that remains is the one the paper could carry: one project, 20 robots, four sites, conditions attached.</p>
<p>Wording changes that do not alter a fact, a clearer verb, a broken sentence, may be fixed without a log line. If you cannot tell whether a change was substantive, ask. We would rather explain a small edit than have you guess.</p>
<h2>What we need from you</h2>
<p>The report that works is short. Link to the article. Quote the sentence. Give us a source we can open that shows the better version. A general sense that a story "feels off" is a reason for us to reread it, and it is a slow reason. A URL is a fast one.</p>
{contact_block}
<p>Public issues are acceptable for corrections. Don't put private personal information in one. Customer names, home addresses, unpublished medical details, anything of that sort stays out of a public thread even if you think it helps the correction. If the fix depends on material that is not public, use the form instead.</p>
<h2>What a correction is not</h2>
<p>A company that dislikes a sourced sentence can write to us. If the sentence matches the source, we will not pull it to make the page more comfortable. If the source was wrong and a better document exists, we will change the sentence and say we changed it. Analysis blocks are opinions and can be revised when we think they are badly reasoned. They are still labelled as analysis, not smuggled back into the news paragraphs.</p>
<p>Guides and explainers are corrected the same way when a cited figure changes or we misstate a page. The last updated date on the guide moves. We do not pretend a price comparison checked on 2 November 2026 was rechecked every morning after that. The date in the prose is part of the correction culture. If the date is old, the number might be old. Tell us if you have the newer page.</p>
<h2>Log</h2>
<p>Newest first. The text is the change, not a reprint of the article.</p>
{clog}
"""

def terms_html(name, llc_strong, llc):
    return f"""<h1>Terms of Use</h1>
{shot("humanoid-robot-prices-compared-2026", "Five differently sized generic humanoid robots standing in a row in a bright showroom", "Generated showroom. Not a photo of a store or of robots you can buy from us.")}
<p>These terms govern your use of {name}, owned and operated by {llc_strong} ("we"). By using the site you agree to them. The rest of this page says that in plainer language so you can see what we mean before you rely on a single legal sentence. It is our description of our terms. It is not legal advice to you, and it does not change the operative lines below.</p>
<h2>What you can do with the writing</h2>
<p>The articles, guides and hub notes are our work. You may link to any public page. You may quote a short passage if you credit {name} and link to the piece. A sentence or two, enough to discuss the point, fits that. Pasting a whole guide onto another site, or mirroring the deployment tracker, does not. If you want something larger, a translation, a reprint, a dataset of our headlines, ask on the <a href="contact.html">contact page</a> before you assume it is fine. A missing reply is not a yes.</p>
<p>The RSS feed and the sitemap are there so a reader or a search engine can find new stories. Pulling the feed into a reader is fine. Scraping the site to republish the articles, or to train a product you sell, is not something these terms grant. If that is what you want, write first. Automated access that hammers the site hard enough to get in the way of readers is something we will block if we have to. Ordinary browsing, including a normal crawl, is what the site is for.</p>
<p>Company names, product names and logos in the stories belong to their owners. We use them so a reader can tell which machine a sentence is about. That use is not a sign that the company sponsors the page, and it does not give you a right to use their marks.</p>
<h2>The site is a report, not a product warranty</h2>
<p>We work from cited sources and we still get things wrong. The site is provided "as is," without warranties of any kind. To the fullest extent permitted by law, {llc} is not liable for damages arising from your use of the site. In plain terms: don't treat a news sentence as a guarantee that a robot will ship, that a pilot will start, or that a price page still says what it said when we checked it. The story should carry a date and a source. Your decision to buy, hire, invest or walk onto a factory floor is yours. Nothing here is investment, legal or safety advice for a specific site.</p>
<h2>Governing law</h2>
<p>These terms are governed by the laws of the State of Florida, USA, and any dispute shall be resolved in the state or federal courts located in Florida.</p>
<h2>Changes</h2>
<p>We may update these terms. Continued use after we post a change means you accept the new version. Significant changes should be visible on this page rather than hidden in a footer. The editorial rules for stories are separate and live on the <a href="standards.html">editorial policy</a>. Privacy handling lives on the <a href="privacy.html">privacy page</a>.</p>
<p><em>Plain language sections added 9 December 2026. The warranty, governing law and ownership lines were already the terms.</em></p>
"""

def disclaimer_html(name, llc_strong):
    return f"""<h1>Disclaimer</h1>
{shot("electric-vs-hydraulic-actuators-humanoid-robots", "Humanoid robots working at assembly stations on a clean, bright factory line", "Generated factory line. Not a photo of a company named on this site.")}
<p>Content on {name} is for general information. It is not investment advice, legal advice, safety advice for your workplace, or any other professional advice. We try to tie facts to sources we can open, and we still miss things. A missing caveat in a headline is a mistake, not a promise.</p>
<h2>Funding, listings and prices</h2>
<p>When we report a round, an IPO rumour, or a ticker, we are summarising an announcement or a news report of one. Minerva's pre seed figure is Minerva's release. Noetix's Hong Kong filing, in our story, is a report of a report, and the company had not confirmed it in the sources we had. Agility's description of its Nasdaq listing is Agility's description. None of those articles tells you to buy, sell or hold a security. A published robot price is a company's page on the day we cite. It is not an offer from us, and it may have changed. The price comparison is dated for that reason.</p>
<h2>Pilots, safety and shipping dates</h2>
<p>A company target is a target. "Early 2027," "end of 2027," "from 2027" and "up to" a robot count are the speaker's calendar and ceiling. We do not convert them into a delivery you can book. Safety explainers describe public standards in general language. They are not a risk assessment, a certification, or a statement that a given robot is lawful to operate in your building. If you run a site, your safety case is your own.</p>
<h2>Images and names</h2>
<p>Images are generated illustrations unless the caption says otherwise. They are not photographs of the event in the story. Company and product names are trademarks of their owners, used here for identification. {name} is not affiliated with those companies unless a story says so.</p>
<p>{name} is owned and operated by {llc_strong}. This disclaimer is governed by the laws of the State of Florida, USA. The longer conditions of use are on the <a href="terms.html">terms page</a>. How we correct a bad sentence is on the <a href="corrections.html">corrections</a> page.</p>
<h2>How to read three kinds of headline</h2>
<p>A price headline means a company page had a number on the day we cite. Unitree's G1 from $13,500 and 1X's NEO at $20,000 or $499 a month are that kind of number, and both pages say tax, shipping or delivery limits that the headline cannot hold. If you are spending money, reopen the page. Our <a href="news/humanoid-robot-prices-compared-2026.html">comparison</a> is dated 2 November 2026 for that reason.</p>
<p>A pilot headline means someone named a place, a task, or a future tense. Digit moving totes at Flowery Branch is past tense. AGCO's Hesston agreement is a 2027 pilot that had not started when it was announced. A letter of intent that says "up to" a thousand robots is a ceiling with conditions. The <a href="guides/how-to-read-a-humanoid-pilot-announcement.html">pilot guide</a> walks through those differences. None of them is a promise from us that the robot will be on a floor on a given Monday.</p>
<p>A funding headline means a release or a trade report described a round. It is not a valuation we calculated, and it is not a suggestion to buy or sell anything. If the company has not confirmed a filing, the story should say reported. If we fail that test, use the contact page. The fix is a correction, not a tip on what the stock will do.</p>
"""

def image_policy_html():
    return f"""<h1>Image policy</h1>
<p class="byline">By <a rel="author" href="../about.html">Humanoid News Staff</a></p>
{shot("schaeffler-taicang-humanoids-build-humanoid-actuators", "Humanoid robots working at assembly stations on a clean, bright factory line", "The pictures on the site are generated scenes like this one, not documentation of a named factory.", "../")}
<p>Most images on Humanoid News are generated. They are photoreal on purpose, which is exactly why the caption has to be dull and repetitive. Under each one, the words "AI-generated image" are a link to this page. If you only remember one rule: the picture is not evidence for the story next to it.</p>
<h2>What the picture is, and is not</h2>
<p>A generated scene shows a generic body in a generic room. It does not show the press conference, the factory, the failed landing, or the robot model named in the headline. We do not generate images of real, identifiable people and pass them off as coverage. We do not paste a company logo onto a fake product shot. When an article is about one machine, the image note in our files says the scene is not that machine. The caption on the page is the short version of that note.</p>
<p>We would rather run a clearly labelled illustration than a real photograph we do not have the rights to use. Third party photos, when they appear, should carry the photographer, the licence and a link to the original. If you find a picture that has none of that, and is not labelled as generated, tell us on the <a href="../contact.html">contact page</a>. A missing caption is a defect, not a style choice.</p>
<h2>Why the pictures look like photos</h2>
<p>Readers skim. A grey box where a figure should be makes a long explainer harder to use, and a news page harder to scan. Generated photos give each story a picture without borrowing someone else's camera work. The cost of that choice is confusion, so the label is mandatory and it is a link, not a tooltip you can miss. The <a href="../standards.html">editorial policy</a> says the same thing in the newsroom rules: a picture is not a source.</p>
<p>You will see the same kind of scene more than once, a lab, a line, a warehouse aisle. Reuse is fine. Pretending two different stories share a real photograph is not. If a guide and a news story use one file, both captions should still say the image is generated.</p>
<h2>Sharing a page, and the files themselves</h2>
<p>Linking to an article is the right way to share it. A screenshot of the page will include the caption if you capture the figure, and that caption is part of the share. Downloading the image file and reposting it as "the robot from the story" strips the context and misleads people. Don't. The homepage hero is the same kind of file: a generated scene of a metallic figure in a factory, labelled on the page, used as the default social image when a story has no picture of its own. It is not a photo of a product launch.</p>
<p>We keep a record of which source file was used for which story, including the note that the scene is generic. That record is how we stop a later edit from swapping in an unlabelled picture. If you are a publisher and you want to license a real photograph, you will not find it here. Follow the story's source links and ask the company or the outlet that was in the room.</p>
<h2>What to trust instead</h2>
<p>Trust the source list. If the claim is a price, the Unitree page or the 1X order page is the document. If the claim is a fall, the outlet that described the landing is the document. The figure above the headline will not settle an argument about either one. For how we correct a caption or a story, see <a href="../corrections.html">corrections</a>.</p>
<p><em>Last updated: 9 December 2026.</em></p>
"""
