/**
 * 健身计划定时提醒（纯前端，存 localStorage）
 */
function setReminder(time, planName, planId) {
    const now = new Date();
    const target = new Date();
    const [hours, minutes] = time.split(":");
    target.setHours(parseInt(hours, 10), parseInt(minutes, 10), 0, 0);

    let diff = target - now;
    if (diff <= 0) {
        diff += 24 * 60 * 60 * 1000;
    }

    const reminder = { time, planName, planId };
    localStorage.setItem("reminder", JSON.stringify(reminder));

    setTimeout(function () {
        alert("⏰ 提醒：到了执行「" + planName + "」的时间啦！");
    }, diff);

    return reminder;
}

function loadReminder() {
    const raw = localStorage.getItem("reminder");
    if (!raw) {
        return null;
    }

    try {
        const reminder = JSON.parse(raw);
        if (reminder && reminder.time && reminder.planName) {
            setReminder(reminder.time, reminder.planName, reminder.planId);
        }
        return reminder;
    } catch (e) {
        return null;
    }
}

function clearReminder() {
    localStorage.removeItem("reminder");
}
