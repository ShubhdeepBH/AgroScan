"""
Disease information and advisory metadata for the 38 PlantVillage classes.
Provides verified disease descriptions, biological causes, observable symptoms,
and practical, evidence-based agricultural recommendations.
"""

DISEASE_INFO = {
    "apple apple scab": {
        "crop": "Apple",
        "disease": "Apple Scab",
        "status": "Diseased",
        "pathogen": "Venturia inaequalis (Fungus)",
        "description": "A serious fungal disease producing dark, scabby lesions on leaves and fruit, causing premature defoliation.",
        "symptoms": [
            "Olive-green to brown velvety spots on leaf surfaces",
            "Yellowing and premature drop of infected leaves",
            "Cracked, corky scabs on fruit skin"
        ],
        "prevention": "Prune trees to improve air circulation and clear fallen leaves in autumn to eliminate overwintering spores.",
        "treatment": "Apply sulfur or copper-based preventative fungicide in early spring at bud break. Captan or Mancozeb for active infections."
    },
    "apple black rot": {
        "crop": "Apple",
        "disease": "Black Rot",
        "status": "Diseased",
        "pathogen": "Botryosphaeria obtusa (Fungus)",
        "description": "Causes leaf spots known as 'frog-eye', fruit rot, and trunk cankers on apple trees.",
        "symptoms": [
            "Circular purple spots on leaves expanding to brown centers with purple borders",
            "Rotting fruit with concentric brown and black rings",
            "Sunken cankers on branches"
        ],
        "prevention": "Remove dead wood, mummified fruits, and infected twigs. Disinfect pruning shears between cuts.",
        "treatment": "Apply fungicides such as Captan or Thiophanate-methyl starting from pink bud through petal fall."
    },
    "apple cedar apple rust": {
        "crop": "Apple",
        "disease": "Cedar Apple Rust",
        "status": "Diseased",
        "pathogen": "Gymnosporangium juniperi-virginianae (Fungus)",
        "description": "A heteroecious rust requiring both apple/crabapple and eastern red cedar/juniper hosts to complete its life cycle.",
        "symptoms": [
            "Bright orange-yellow circular spots on upper leaf surfaces",
            "Small raised fruiting bodies with tube-like spore horns underneath",
            "Severe infections cause defoliation and weakened trees"
        ],
        "prevention": "Plant rust-resistant apple cultivars. Remove cedar galls or maintain separation from juniper species if practical.",
        "treatment": "Apply preventative fungicides like Myclobutanil or Mancozeb when flower buds turn pink."
    },
    "apple healthy": {
        "crop": "Apple",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Leaf exhibits normal coloration, intact epidermal structure, and vigorous foliage without pathogen lesions.",
        "symptoms": [
            "Even green pigmentation across the leaf blade",
            "No necrotic spots, powdery coatings, or deformities"
        ],
        "prevention": "Maintain balanced seasonal pruning, drip irrigation, and annual soil nutrient management.",
        "treatment": "No disease intervention required. Continue routine orchard monitoring."
    },
    "blueberry healthy": {
        "crop": "Blueberry",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Vibrant, green foliage with healthy vein structure and no signs of bacterial or fungal infection.",
        "symptoms": [
            "Smooth, lustrous leaf margins",
            "Uniform green tissue with no chlorosis or leaf spots"
        ],
        "prevention": "Ensure acidic soil pH (4.5 to 5.5), consistent mulch layer, and adequate moisture.",
        "treatment": "No treatment required. Maintain proper soil acidity and organic fertilization."
    },
    "cherry including sour powdery mildew": {
        "crop": "Cherry",
        "disease": "Powdery Mildew",
        "status": "Diseased",
        "pathogen": "Podosphaera clandestina (Fungus)",
        "description": "Fungal infection that coats foliage and fruit with white mycelium, causing leaf curling and distorted growth.",
        "symptoms": [
            "White powdery patches on undersides of young leaves",
            "Upward leaf curling and blister-like leaf distortions",
            "Stunted growth on new terminal shoots"
        ],
        "prevention": "Prune inner canopy to allow light and airflow. Avoid overhead irrigation late in the day.",
        "treatment": "Apply horticultural oils, potassium bicarbonate, or sulfur fungicides at first sign of disease."
    },
    "cherry including sour healthy": {
        "crop": "Cherry",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Normal, healthy cherry foliage exhibiting uniform deep green pigmentation and intact leaf edges.",
        "symptoms": [
            "Intact serrated leaf margins",
            "No mildew film, bacterial spots, or wilting"
        ],
        "prevention": "Maintain standard canopy aeration and balanced nitrogen feeding.",
        "treatment": "No treatment needed. Continue seasonal care."
    },
    "corn maize cercospora leaf spot gray leaf spot": {
        "crop": "Corn (Maize)",
        "disease": "Cercospora / Gray Leaf Spot",
        "status": "Diseased",
        "pathogen": "Cercospora zeae-maydis (Fungus)",
        "description": "One of the most destructive foliar diseases in maize, thriving in warm, humid weather and no-till fields.",
        "symptoms": [
            "Narrow, rectangular tan to gray lesions parallel to leaf veins",
            "Lesions bordered by leaf veins giving sharp, blocky edges",
            "Severe blighting and premature leaf death across lower canopy"
        ],
        "prevention": "Rotate crops with non-grass species (e.g., soybeans). Choose resistant hybrid seed varieties.",
        "treatment": "Apply foliar strobilurin or triazole fungicides (e.g., Azoxystrobin, Pyraclostrobin) before silking if disease pressure is high."
    },
    "corn maize common rust": {
        "crop": "Corn (Maize)",
        "disease": "Common Rust",
        "status": "Diseased",
        "pathogen": "Puccinia sorghi (Fungus)",
        "description": "Fungal disease spread by windborne spores from southern regions, prevalent during cool, humid conditions.",
        "symptoms": [
            "Oval to elongated golden-brown to cinnamon-brown pustules on both leaf surfaces",
            "Powdery rust spores rub off easily on fingers",
            "Yellowing around heavily infected leaf tissue"
        ],
        "prevention": "Plant resistant hybrid maize varieties. Practice early planting to escape peak spore dispersal.",
        "treatment": "Fungicide spray (e.g., Propiconazole) is only economical if rust appears before tasseling on susceptible hybrids."
    },
    "corn maize northern leaf blight": {
        "crop": "Corn (Maize)",
        "disease": "Northern Leaf Blight",
        "status": "Diseased",
        "pathogen": "Exserohilum turcicum (Fungus)",
        "description": "Causes large cigar-shaped necrotic lesions that reduce photosynthesizing leaf area and stunt grain fill.",
        "symptoms": [
            "Long elliptical, grayish-green to tan lesions (2.5 to 15 cm long)",
            "Dark powdery fungal spores develop inside lesions under damp weather",
            "Leaves turn grayish-brown and resemble frost damage"
        ],
        "prevention": "Rotate crops and incorporate infected crop residues into soil. Plant resistant seed hybrids.",
        "treatment": "Apply targeted fungicides (e.g., Azoxystrobin + Difenoconazole) at early onset between V6 and tasseling."
    },
    "corn maize healthy": {
        "crop": "Corn (Maize)",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Robust, green maize leaf with clear parallel venation and no fungal pustules or blight streaks.",
        "symptoms": [
            "Broad, elongated green blade with intact vascular veins",
            "No lesions, rust pustules, or edge scorch"
        ],
        "prevention": "Maintain soil nitrogen levels, weed suppression, and proper field drainage.",
        "treatment": "No action needed. Continue standard crop monitoring."
    },
    "grape black rot": {
        "crop": "Grape",
        "disease": "Black Rot",
        "status": "Diseased",
        "pathogen": "Guignardia bidwellii (Fungus)",
        "description": "Devastating grape disease affecting all green tissue, turning infected berries into hard, shriveled black mummies.",
        "symptoms": [
            "Small circular reddish-brown leaf spots with tiny black speckles (pycnidia)",
            "Sunken cankers on green shoots",
            "Berries turn brown, rot rapidly, and shrivel into black mummies"
        ],
        "prevention": "Prune out mummified berry clusters and infected canes during dormancy. Ensure good sun exposure.",
        "treatment": "Apply protectant fungicides (Mancozeb, Captan) or sterol inhibitors from early bud break to post-bloom."
    },
    "grape esca black measles": {
        "crop": "Grape",
        "disease": "Esca (Black Measles)",
        "status": "Diseased",
        "pathogen": "Phaeomoniella chlamydospora and Phaeoacremonium species (Fungal complex)",
        "description": "A complex vascular disease in mature vines leading to 'tiger-stripe' leaf patterns and spotted berry skins.",
        "symptoms": [
            "Interveinal yellow or red striping on leaves creating a distinct 'tiger-stripe' appearance",
            "Dark brown to purple spots ('measles') on ripening berries",
            "Sudden vine wilting and leaf drop in hot weather"
        ],
        "prevention": "Avoid large pruning wounds during wet weather. Protect pruning cuts with pruning wound sealants.",
        "treatment": "No chemical cure once vine is colonized. Prune out dead cordons or retrain new trunks from below ground level."
    },
    "grape leaf blight isariopsis leaf spot": {
        "crop": "Grape",
        "disease": "Leaf Blight (Isariopsis)",
        "status": "Diseased",
        "pathogen": "Pseudocercospora cladosporioides / Isariopsis clavispora (Fungus)",
        "description": "Late-season foliar disease leading to premature leaf shedding and reduced sugar accumulation in grapes.",
        "symptoms": [
            "Irregular reddish-brown lesions with darker borders on leaves",
            "Velvety brown spore masses on the lower leaf surface",
            "Severe infections cause early leaf drop before harvest"
        ],
        "prevention": "Promote canopy air circulation through shoot positioning and leaf pulling around clusters.",
        "treatment": "Copper or sulfur sprays used for mildew control typically suppress Isariopsis leaf blight."
    },
    "grape healthy": {
        "crop": "Grape",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Vigorous palmate grape leaf with uniform chlorophyll distribution and healthy veins.",
        "symptoms": [
            "Uniform green leaf blade with intact lobes and margins",
            "No spots, necrotic margins, or powder residue"
        ],
        "prevention": "Ensure good canopy sunlight penetration, trellis maintenance, and balanced potassium nutrition.",
        "treatment": "No treatment required. Maintain preventative organic sprays."
    },
    "orange haunglongbing citrus greening": {
        "crop": "Orange / Citrus",
        "disease": "Huanglongbing (Citrus Greening)",
        "status": "Diseased",
        "pathogen": "Candidatus Liberibacter asiaticus (Bacteria vectored by Asian Citrus Psyllid)",
        "description": "One of the world's most destructive citrus diseases, causing mottled leaves, bitter lopsided fruit, and tree death.",
        "symptoms": [
            "Asymmetric, blotchy yellow mottling crossing leaf veins",
            "Thickened, corky veins that stand out on leaf undersides",
            "Small, lopsided fruit that remain green at bottom and taste bitter"
        ],
        "prevention": "Plant certified disease-free rootstock. Control the insect vector (Asian citrus psyllid) using targeted systemic treatments.",
        "treatment": "Incurable once infected. Infected trees should be removed to safeguard surrounding orchards."
    },
    "peach bacterial spot": {
        "crop": "Peach",
        "disease": "Bacterial Spot",
        "status": "Diseased",
        "pathogen": "Xanthomonas arboricola pv. pruni (Bacteria)",
        "description": "Bacterial disease causing 'shot-hole' perforation on leaves, fruit cracking, and twig cankers in stone fruits.",
        "symptoms": [
            "Small, angular, water-soaked leaf spots turning purple-brown",
            "Centers of spots fall out leaving a 'shot-hole' appearance",
            "Sunken, gum-producing lesions and deep cracks on fruit"
        ],
        "prevention": "Select resistant peach cultivars. Avoid planting in overly sandy, windy sites that cause micro-abrasions.",
        "treatment": "Apply copper bactericides during dormancy and oxytetracycline sprays during early fruit development."
    },
    "peach healthy": {
        "crop": "Peach",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Healthy lanceolate peach leaf showing smooth margins, supple texture, and clear venation.",
        "symptoms": [
            "Clean green surface without perforations or curling",
            "No gumming or bacterial lesions"
        ],
        "prevention": "Maintain dormant pruning, balanced micronutrient feeding, and pest monitoring.",
        "treatment": "No treatment required. Continue standard orchard maintenance."
    },
    "pepper bell bacterial spot": {
        "crop": "Bell Pepper",
        "disease": "Bacterial Spot",
        "status": "Diseased",
        "pathogen": "Xanthomonas campestris pv. vesicatoria (Bacteria)",
        "description": "Bacterial pathogen that causes heavy defoliation and blistered fruit, leading to major yield loss in hot, wet conditions.",
        "symptoms": [
            "Small, water-soaked spots on foliage turning brown with yellow halos",
            "Leaf spots become necrotic and cause extensive defoliation",
            "Raised, scab-like warts or pustules on pepper pods"
        ],
        "prevention": "Use certified pathogen-free seed. Rotate crops away from solanaceous plants for at least two years.",
        "treatment": "Apply fixed copper bactericides combined with Mancozeb at early plant stages; avoid working in wet foliage."
    },
    "pepper bell healthy": {
        "crop": "Bell Pepper",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Vibrant, deep green bell pepper leaf with smooth texture and sturdy cell structure.",
        "symptoms": [
            "Entire leaf margins without yellow borders or lesions",
            "Healthy turgor pressure and uniform color"
        ],
        "prevention": "Ensure good drainage, drip irrigation, and calcium-rich fertilizing to avoid blossom end rot.",
        "treatment": "No treatment needed. Continue good cultural practices."
    },
    "potato early blight": {
        "crop": "Potato",
        "disease": "Early Blight",
        "status": "Diseased",
        "pathogen": "Alternaria solani (Fungus)",
        "description": "Common fungal disease attacking older leaves first, characterized by diagnostic 'target-board' concentric rings.",
        "symptoms": [
            "Dark brown to black spots with concentric rings resembling a target board",
            "Yellow chlorotic halos surrounding expanding lesions",
            "Lower leaves dry up, turn brown, and drop from the plant"
        ],
        "prevention": "Use certified seed tubers. Maintain plant vigor with balanced nitrogen; avoid plant water stress.",
        "treatment": "Apply protectant fungicides like Chlorothalonil or Mancozeb before canopy closure and repeat every 7-10 days."
    },
    "potato late blight": {
        "crop": "Potato",
        "disease": "Late Blight",
        "status": "Diseased",
        "pathogen": "Phytophthora infestans (Oomycete)",
        "description": "Extremely aggressive water mold responsible for the Irish Potato Famine; capable of destroying entire fields within days.",
        "symptoms": [
            "Large, dark, water-soaked irregular spots on leaves that quickly turn purplish-black",
            "Delicate white cottony mildew visible on leaf undersides in high humidity",
            "Foul decaying odor and rapid collapse of foliage and stems"
        ],
        "prevention": "Plant certified disease-free seed potatoes. Eliminate cull piles and volunteer potato plants.",
        "treatment": "Apply preventive fungicides (Chlorothalonil, Mancozeb) or systemic products (Metalaxyl, Cymoxanil) at first alert."
    },
    "potato healthy": {
        "crop": "Potato",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Clean, compound potato foliage showing deep green pigmentation, crisp leaf texture, and healthy stems.",
        "symptoms": [
            "Uniform coloration with intact leaflet borders",
            "No water-soaked spots, target rings, or white mold"
        ],
        "prevention": "Proper hilling, drip irrigation at ground level, and good crop rotation.",
        "treatment": "No disease intervention required. Continue regular scouting."
    },
    "raspberry healthy": {
        "crop": "Raspberry",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Healthy serrated raspberry leaflets with intact cuticle, clear veins, and no viral mosaic or fungal blights.",
        "symptoms": [
            "Fresh green leaves with soft silvery undersides",
            "No curling, yellow mottling, or cane lesions"
        ],
        "prevention": "Prune out spent floricanes after harvest to improve aeration and light penetration.",
        "treatment": "No treatment required. Maintain trellis and mulch."
    },
    "soybean healthy": {
        "crop": "Soybean",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Normal trifoliate soybean leaves with uniform green color and no bacterial pustules or rust spots.",
        "symptoms": [
            "Clean trifoliate structure with uniform color",
            "Absence of yellow stippling or necrotic spots"
        ],
        "prevention": "Rotate crops with non-legumes, use certified seed, and avoid soil compaction.",
        "treatment": "No action needed. Maintain routine field checks."
    },
    "squash powdery mildew": {
        "crop": "Squash",
        "disease": "Powdery Mildew",
        "status": "Diseased",
        "pathogen": "Podosphaera xanthii (Fungus)",
        "description": "Rapidly spreading superficial fungus covering cucurbit foliage with talcum-powder-like white spore mats.",
        "symptoms": [
            "Circular white powdery patches on upper and lower leaf surfaces",
            "Patches merge to cover entire leaves, turning them yellow and brittle",
            "Premature senescence of leaves leads to sunscald on developing squash"
        ],
        "prevention": "Plant resistant squash varieties. Space plants generously to maximize airflow.",
        "treatment": "Apply organic potassium bicarbonate, neem oil, or sulfur at first spot. Systemic fungicides for heavy pressure."
    },
    "strawberry leaf scorch": {
        "crop": "Strawberry",
        "disease": "Leaf Scorch",
        "status": "Diseased",
        "pathogen": "Diplocarpon earlianum (Fungus)",
        "description": "Fungal infection causing purplish blotches that merge, giving the foliage a scorched, burnt appearance.",
        "symptoms": [
            "Numerous irregular dark purple to brownish spots (1 to 5 mm)",
            "Spots lack the white centers characteristic of leaf spot",
            "Leaf margins curl upward and dry out, appearing scorched"
        ],
        "prevention": "Renovate beds after harvest; mow and dispose of diseased old foliage. Avoid overhead irrigation.",
        "treatment": "Apply fungicides such as Captan or Thiram in spring when new foliage emerges."
    },
    "strawberry healthy": {
        "crop": "Strawberry",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Healthy trifoliate strawberry foliage with rich green color, intact serrations, and firm texture.",
        "symptoms": [
            "Vibrant green trifoliate leaflets with clean margins",
            "No purple lesions, scorching, or mildew"
        ],
        "prevention": "Use straw mulch to keep leaves off damp soil; maintain clean drip irrigation.",
        "treatment": "No treatment required. Continue standard bed management."
    },
    "tomato bacterial spot": {
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "status": "Diseased",
        "pathogen": "Xanthomonas species (Bacteria)",
        "description": "Destructive bacterial disease causing greasy leaf spots, defoliation, and rough brown scabs on green tomatoes.",
        "symptoms": [
            "Small (less than 3 mm) dark, water-soaked circular to angular lesions",
            "Lesions develop yellow halos and necrotic centers",
            "Severely diseased foliage turns brown, withers, and drops prematurely"
        ],
        "prevention": "Use clean certified seeds. Do not work in tomato rows when leaves are wet from rain or dew.",
        "treatment": "Apply copper hydroxide mixed with Mancozeb to delay bacterial spread; remove severely infected plants."
    },
    "tomato early blight": {
        "crop": "Tomato",
        "disease": "Early Blight",
        "status": "Diseased",
        "pathogen": "Alternaria linariae / Alternaria solani (Fungus)",
        "description": "Ubiquitous fungal disease starting on lower older leaves, characterized by distinctive bullseye concentric rings.",
        "symptoms": [
            "Circular brown-black spots with concentric target-board rings",
            "Surrounding tissue turns yellow (chlorotic halo)",
            "Progressive defoliation from bottom of the vine upward"
        ],
        "prevention": "Mulch soil around base of plants to prevent soil splash. Stake vines off ground and prune lower suckers.",
        "treatment": "Apply preventative fungicides like Chlorothalonil, Copper, or biofungicides (Bacillus subtilis) every 7-14 days."
    },
    "tomato late blight": {
        "crop": "Tomato",
        "disease": "Late Blight",
        "status": "Diseased",
        "pathogen": "Phytophthora infestans (Oomycete)",
        "description": "Extremely fast-moving pathogen thriving in cool, wet weather, turning tomato vines and fruit black within days.",
        "symptoms": [
            "Large, dark, water-soaked oily lesions on leaves and stems",
            "White velvety fungal fuzz visible on leaf undersides in wet conditions",
            "Rapid plant collapse; firm brown greasy rot on green and ripe fruit"
        ],
        "prevention": "Ensure good plant spacing and sunny exposure. Avoid overhead sprinklers; plant resistant cultivars.",
        "treatment": "Immediate application of protective copper or systemic fungicides (Mandipropamid, Cymoxanil). Destroy hopelessly infected vines."
    },
    "tomato leaf mold": {
        "crop": "Tomato",
        "disease": "Leaf Mold",
        "status": "Diseased",
        "pathogen": "Passalora fulva / Cladosporium fulvum (Fungus)",
        "description": "Foliar disease frequent in greenhouses and humid gardens, causing pale yellow upper leaf spots and velvety olive mold below.",
        "symptoms": [
            "Pale green to yellowish patches on upper leaf surfaces",
            "Olive-green to grayish velvety fungal growth directly beneath spots",
            "Leaves curl, turn brown, and drop prematurely"
        ],
        "prevention": "Maximize greenhouse ventilation and lower relative humidity below 85%. Avoid wetting leaves.",
        "treatment": "Apply copper-based fungicides or biofungicides upon first detection."
    },
    "tomato septoria leaf spot": {
        "crop": "Tomato",
        "disease": "Septoria Leaf Spot",
        "status": "Diseased",
        "pathogen": "Septoria lycopersici (Fungus)",
        "description": "One of the most destructive leaf spot diseases in tomatoes, causing heavy defoliation and sunscald on exposed fruit.",
        "symptoms": [
            "Numerous small circular spots (1.5 to 3 mm) with dark brown margins and gray/white centers",
            "Tiny black specks (pycnidia) clearly visible inside spot centers",
            "Starts on lowest leaves and progresses upward"
        ],
        "prevention": "Rotate crops away from tomatoes for 2-3 years. Mulch soil to prevent rain splash of fungal spores.",
        "treatment": "Apply Chlorothalonil or copper-based sprays every 7-10 days starting right after transplanting."
    },
    "tomato spider mites two spotted spider mite": {
        "crop": "Tomato",
        "disease": "Two-Spotted Spider Mites",
        "status": "Pest Damage",
        "pathogen": "Tetranychus urticae (Arachnid Pest)",
        "description": "Sap-sucking microscopic mites that multiply rapidly in hot, dry conditions, draining plant chlorophyll and creating fine webs.",
        "symptoms": [
            "Fine yellow or white stippling (speckling) across leaf surfaces",
            "Leaves turn bronze or yellowish and dry out like parchment",
            "Fine silky webbing visible on leaf undersides and branch forks"
        ],
        "prevention": "Avoid drought stress and dusty conditions. Encourage natural predators like lacewings and predatory mites.",
        "treatment": "Spray leaf undersides with insecticidal soap, horticultural oil, or neem oil. For severe infestations, use specific miticides."
    },
    "tomato target spot": {
        "crop": "Tomato",
        "disease": "Target Spot",
        "status": "Diseased",
        "pathogen": "Corynespora cassiicola (Fungus)",
        "description": "Fungal disease causing target-like lesions on foliage, stems, and fruit in warm, humid climates.",
        "symptoms": [
            "Small water-soaked pinpoint spots expanding to circular lesions with light brown centers and dark borders",
            "Concentric rings may appear, often confused with early blight",
            "Lesions crack and cause defoliation"
        ],
        "prevention": "Ensure wide row spacing, remove lower suckers, and eradicate weeds from field borders.",
        "treatment": "Apply protectant or systemic fungicides (e.g., Azoxystrobin, Chlorothalonil) on a 10-day cycle."
    },
    "tomato tomato yellow leaf curl virus": {
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "status": "Viral Infection",
        "pathogen": "Begomovirus (Transmitted by Sweetpotato Whitefly Bemisia tabaci)",
        "description": "Viral disease causing severe stunting, erect growth, and upward leaf curling, preventing fruit production.",
        "symptoms": [
            "Strong upward cupping and curling of young leaflets",
            "Prominent yellow chlorosis along leaf margins",
            "Stunted, bushy plant stature and heavy flower drop"
        ],
        "prevention": "Plant TYLCV-resistant varieties. Use fine insect netting (50-mesh) and yellow sticky traps to control whiteflies.",
        "treatment": "No cure for plant viruses. Remove and bag infected plants immediately to prevent whitefly transmission to neighbors."
    },
    "tomato tomato mosaic virus": {
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus (ToMV)",
        "status": "Viral Infection",
        "pathogen": "Tobamovirus (Mechanically transmitted / seed-borne)",
        "description": "Extremely stable virus transmitted readily on hands, tools, and clothing, causing mottled, distorted foliage.",
        "symptoms": [
            "Mottling of light and dark green mosaic patterns on leaves",
            "Distorted 'fern-like' or 'shoestring' leaf shapes",
            "Stunted plant growth and uneven internal browning of fruit"
        ],
        "prevention": "Wash hands with soap and disinfect pruning shears. Smokers should avoid handling plants without washing hands.",
        "treatment": "Incurable. Rogue out and destroy infected plants. Do not compost infected plant residues."
    },
    "tomato healthy": {
        "crop": "Tomato",
        "disease": "Healthy Leaf",
        "status": "Healthy",
        "pathogen": "None",
        "description": "Vibrant, green compound tomato leaves with intact margins, firm petioles, and no fungal lesions or pest stippling.",
        "symptoms": [
            "Uniform deep green foliage with natural glandular hairs",
            "No necrotic spots, viral curling, or powdery residues"
        ],
        "prevention": "Maintain consistent drip irrigation, cage/stake support, and balanced potassium-to-nitrogen ratio.",
        "treatment": "No treatment required. Continue regular scouting and preventive cultural care."
    }
}


def get_disease_info(label: str) -> dict:
    """
    Safely retrieves disease advisory information for a given class label.
    Normalizes label string to handle varying capitalization and formatting.
    """
    clean_label = label.strip().lower()
    if clean_label in DISEASE_INFO:
        return DISEASE_INFO[clean_label]

    # Fallback for unmapped or approximate labels
    return {
        "crop": label.split()[0].capitalize() if label else "Unknown",
        "disease": label.capitalize() if label else "Unknown Condition",
        "status": "Unknown",
        "pathogen": "Unspecified",
        "description": "Detailed metadata is not currently available for this specific class index.",
        "symptoms": ["Consult local agricultural extension service for visual diagnosis."],
        "prevention": "Maintain proper sanitation, crop rotation, and balanced irrigation.",
        "treatment": "Submit a physical sample to a certified plant pathology laboratory."
    }
