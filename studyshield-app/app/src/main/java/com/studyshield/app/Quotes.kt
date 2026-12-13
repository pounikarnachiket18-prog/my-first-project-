package com.studyshield.app

/** Motivation lines. Add your own at the end of the list. */
object Quotes {
    val all = listOf(
        "Arise, awake, and stop not till the goal is reached." to "Swami Vivekananda",
        "Dream is not that which you see while sleeping, it is something that does not let you sleep." to "A. P. J. Abdul Kalam",
        "It always seems impossible until it is done." to "Nelson Mandela",
        "You have a right to your actions, but never to the fruits of your actions." to "Bhagavad Gita 2.47",
        "Success is the sum of small efforts, repeated day in and day out." to "Robert Collier",
        "Hard work beats talent when talent doesn't work hard." to "Tim Notke",
        "Discipline is choosing between what you want now and what you want most." to "",
        "A Short lasts 30 seconds. The regret of a missed rank lasts a year." to "",
        "Every reel you skip is one more question you will get right." to "",
        "The RBI does not recruit people who scroll. It recruits people who study." to "",
        "Ek ghanta aur. Bas ek ghanta aur. Yahi toh farak banata hai." to "",
        "Jo aaj mehnat karega, wahi kal Mint Street pe baithega." to "",
        "Phone neeche, kitaab upar. Sapna RBI ka hai, reels ka nahi." to "",
        "Thakaan sabko hoti hai. Officer wahi banta hai jo phir bhi padhta hai." to "",
        "Mehnat itni khamoshi se karo ki result shor macha de." to "",
        "Kal ka topper aaj padh raha hai. Tum kya kar rahe ho?" to "",
        "Ruko mat. Thako mat. Haar mat maano." to "",
        "Your competition is revising right now." to "",
        "Small daily progress beats occasional heroic effort." to "",
        "Motivation gets you started. Habit keeps you going." to "",
        "Don't count the days. Make the days count." to "",
        "The pain of discipline weighs ounces. The pain of regret weighs tons." to "",
        "Focus on the next 25 minutes. That is all you have to win." to "",
        "The exam does not care how you felt today. Show up anyway." to "",
        "Future you is watching. Make them proud." to "",
        "One more chapter. One more mock. One step closer to Grade A." to "",
        "Read the Economic Survey, not the comments section." to "",
        "Distraction is free. Your dream is not." to "",
        "Your selection letter is on the other side of these hours." to "",
        "Discipline today, designation tomorrow." to ""
    )

    fun random(): Pair<String, String> = all.random()
}
