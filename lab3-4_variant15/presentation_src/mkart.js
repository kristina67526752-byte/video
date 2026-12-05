const a=require('./art.js'),sharp=require('sharp');
const jobs={bg_hero:a.hero(),bg_night:a.night(true),bg_night2:a.night(false),bg_light:a.light(),bg_red:a.red(),
 s_tower_r:a.spotTower('#F2545B'),s_tower_g:a.spotTower('#58C08A'),s_house:a.spotHouse(),s_env:a.spotEnvelope(),s_globe:a.spotGlobe(),s_gift:a.spotGift(),s_snowman:a.spotSnowman(),s_mug:a.spotMug(),
 o_red:a.ornament('#C8374A'),o_green:a.ornament('#2E8A5E'),o_gold:a.ornament('#E0A526'),o_blue:a.ornament('#2F6FA8'),o_navy:a.ornament('#1E3A5F')};
(async()=>{for(const [k,v] of Object.entries(jobs)){await sharp(Buffer.from(v),{density:k.startsWith('bg')?72:144}).png().toFile('r/'+k+'.png')}console.log('done')})();
