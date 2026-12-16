x = 10:10:200;
my = [69.35,77.02,80.09,81.60,82.92,83.43,83.90,84.73,85.24,85.55,85.55,86.02,86.21,86.46,86.72,86.81,86.92,87.22,87.17,87.28];
my=my/100;
krum = [0.6671 0.7553 0.7875 0.795 0.8101 0.8192 0.8266 0.835 0.8407 0.8426 0.8467 0.85 0.8529 0.8525 0.8583 0.8604 0.8599 0.8615 0.8633 0.8621];
user = [0.6212 0.7324 0.77 0.7839 0.8002 0.8034 0.8138 0.8258 0.8279 0.8286 0.8312 0.8384 0.8362 0.8415 0.8415 0.845 0.8418 0.8417 0.8474 0.8469];
avg = [0.6714 0.7616 0.7901 0.8056 0.8181 0.8238 0.8333 0.8376 0.8452 0.8476 0.8495 0.8517 0.8545 0.8561 0.8594 0.8614 0.861 0.8616 0.8629 0.8652];

mc = [62, 107, 7] / 255;
kc = [237, 177, 32] / 255;
uc = [126, 47, 142] / 255;
ac = [217, 83, 25] / 255;
% Create a new figure.
% figure;

% Set the figure aspect ratio, for example 16:9.
desiredAspectRatio = 7.7/6;
width = 6; % Set the figure width.
height = width / desiredAspectRatio; % Calculate the height from the aspect ratio.
set(gcf, 'Position', [100, 100, width * 100, height * 100]); % Set the figure window position and size.

% Plot four lines, set their colors, styles, and widths, and add labels.
plot(x, my, '-', 'Marker', '^', 'Color', mc, 'LineWidth', 1.5, 'DisplayName', 'BIT-FL');
hold on; % Keep the current plot to add more lines.

plot(x, krum, '-.', 'Marker', 'v', 'Color', kc, 'LineWidth', 1.5, 'DisplayName', 'Multi-Krum');
plot(x, user, ':', 'Marker', 'o', 'Color', uc, 'LineWidth', 1.5, 'DisplayName', 'UDP-FL');
plot(x, avg, '--', 'Marker', 's', 'Color', ac, 'LineWidth', 1.5, 'DisplayName', 'FedAvg');

legend('Location', 'Best', 'FontWeight', 'bold');

set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');

xlabel('Number of Training Rounds', 'FontWeight', 'bold');
ylabel('Test Accuracy', 'FontWeight', 'bold');
xlim([22, 205]); % Set the axis limits.
xticks(25:25:205); % Set the tick positions.
ylim([0.7, 0.885]); % Set the axis limits.
yticks(0.7:0.05:0.85); % Set the tick positions.

%set(gcf, 'PaperPosition', );%Set the figure position.
%set(gcf, 'PaperSize', [15 15])
exportgraphics(gcf, './image/80_nonatt_test_mnist.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
hold off;
