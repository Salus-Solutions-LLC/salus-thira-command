import loc from 'wix-location-frontend';
import seo from 'wix-seo-frontend';
const topics = `terminal-evacuation|Unplanned terminal evacuations|How would every passenger get the alert? Compare evacuation checklists for communication, accessible assistance and safe return to the terminal.
insider-threats|Insider threats at airports|What should staff report when something seems wrong? Explore how airport teams can raise concerns fairly and separate observations from assumptions.
executive-protection|Diplomatic and executive protection|Who makes decisions when a trip changes? Explore the questions leaders and protection teams should settle before departure.
salthira|SalTHIRA™ and risk priorities|Which capability should you strengthen first? See how threats, hazards and the consequences of a gap can inform that decision.
airport-recovery|Airport violence and recovery|What support do passengers and employees need after operations resume? Explore how airports can plan for recovery after violence.
salus-solutions|Meet Salus Solutions|What should you look for in a security adviser? Meet the people behind Salus and learn how their experience informs the work.
cyber-enabled-cargo-theft|Cyber-enabled cargo theft|Where could a fraudulent instruction change a shipment’s destination? Use this paper to review how your team verifies a change before releasing cargo.
emergency-readiness-across-jurisdictions|Emergency readiness across jurisdictions|Who takes the lead when an incident crosses a boundary? Use this paper to examine how neighboring agencies can test their plans together.
independent-assurance-for-texas-school-safety|Texas school safety and independent assurance|What evidence shows that a school safety plan works in practice? Explore questions school leaders can ask about independent review and exercises.
medical-clinics-protecting-care-and-continuity|Medical clinic continuity|How would a clinic maintain patient care during a disruption? Use this paper to identify which services need a backup first.
venue-safety-and-operational-readiness|Venue safety and operational readiness|Can event staff, contractors and responders act on the same instructions? Explore how venue managers can test coordination before guests arrive.
cyber-physical-operational-technology|Cyber risk and operational technology|Which physical operations depend on networked controls? Use this paper to identify where a digital disruption could interrupt essential work.
family-caregivers|Family caregivers and emergency planning|Who can step in if a caregiver cannot reach someone who needs help? Use this paper to start a conversation about backup care and communication.
los-angeles-wildfires-independent-assessment|Los Angeles wildfires and emergency response|What should change after the fires? Explore an independent assessment of the Los Angeles wildfires and consider what to test in your community.
meeting-professionals-industry-risk|Risk management for meeting professionals|Where does a planner’s responsibility end and the venue’s begin? Use this paper to discuss who owns each decision before an event.
synthetic-identity-and-trusted-authority|Synthetic identity and trusted authority|How can a team verify a high-risk request from a familiar name? Explore where identity checks and decision authority can come apart.
texas-flood-of-2025-independent-assessment|2025 Texas flood and emergency coordination|Where could earlier coordination help during a flood? Read the independent assessment of the 2025 Texas flood and identify questions for your next exercise.`.split('\n');
$w.onReady(async function () {
    const { topic, org } = loc.query;
    if (!topic || (org && org !== 'all' && org !== 'salus')) return;
    const row = topics.find(line => line.split('|')[0] === topic);
    if (!row) return;
    const [key, label, description] = row.split('|');
    const href = 'https://www.salus.solutions/discovery-library?topic=' + key;
    const title = label + ' | Salus Discovery Library';
    $w('#text100').text = label;
    $w('#text101').text = description;
    const links = (seo.links || []).filter(x => x.rel !== 'canonical');
    const meta = (seo.metaTags || []).filter(x => !['description','og:title','og:description','og:url','twitter:title','twitter:description'].includes(x.name || x.property));
    await seo.setTitle(title);
    await seo.setLinks([...links, { rel: 'canonical', href }]);
    await seo.setMetaTags([...meta, { name: 'description', content: description },
        { property: 'og:title', content: title }, { property: 'og:description', content: description },
        { property: 'og:url', content: href }, { name: 'twitter:title', content: title },
        { name: 'twitter:description', content: description }]);
});
